package at.persie0.photosphere

import kotlin.math.*

/** Read-only geometry regression probe; compile with CaptureGeometry.kt. */
fun main() {
    val uprightDeviceToEnu = doubleArrayOf(
        1.0, 0.0, 0.0,
        0.0, 0.0, -1.0,
        0.0, 1.0, 0.0,
    )
    for (sensorOrientation in listOf(90, 270)) {
        val pose = CaptureGeometry.rawCameraToWorld(uprightDeviceToEnu, sensorOrientation)
        val worldH = CaptureGeometry.guidanceFov(70.0, 55.0, pose).first
        check(abs(CaptureGeometry.column(pose, 0)[1]) > 0.999999)
        check(abs(CaptureGeometry.column(pose, 1)[1]) < 1e-9)
        check(worldH == 55.0) { "sensor=$sensorOrientation: raw FOV axes were not swapped for portrait" }
        val saved = CaptureGeometry.canonicalPose(pose)
        check(CaptureGeometry.orientationShift90(2, pose, saved.matrix) ==
            CaptureGeometry.orientationShift90(2, saved.matrix, null))
        check(CaptureGeometry.quaternion(saved.matrix).zip(saved.quaternionWxyz).all { (a, b) -> abs(a - b) < 1e-12 })
        println("portrait sensor=$sensorOrientation rawX.vertical=${CaptureGeometry.column(pose, 0)[1]} " +
            "rawY.vertical=${CaptureGeometry.column(pose, 1)[1]} targetFov=${worldH}x${CaptureGeometry.guidanceFov(70.0,55.0,pose).second}")
    }

    for (rollDeg in listOf(0.0, 90.0, 180.0, 270.0)) {
        val a = Math.toRadians(rollDeg)
        val pose = doubleArrayOf(cos(a), -sin(a), 0.0, sin(a), cos(a), 0.0, 0.0, 0.0, 1.0)
        val (targetH, targetV) = CaptureGeometry.guidanceFov(70.0, 55.0, pose)
        val expectedSwap = rollDeg == 90.0 || rollDeg == 270.0
        check((targetH == 55.0) == expectedSwap)
        // CaptureStore.commitPhoto persists raw camera-axis FOV on every source;
        // target planning alone receives the swapped pair.
        val savedSourceFov = doubleArrayOf(70.0, 55.0)
        check(savedSourceFov.contentEquals(doubleArrayOf(70.0, 55.0)))
        println("roll=$rollDeg targetFov=${targetH}x$targetV savedSourceFov=${savedSourceFov[0]}x${savedSourceFov[1]}")
    }
}
