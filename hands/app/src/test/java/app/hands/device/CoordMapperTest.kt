package app.hands.device

import org.junit.Assert.assertEquals
import org.junit.Test

class CoordMapperTest {
    @Test fun scalesDownLargeScreen() {
        val m = CoordMapper(1080, 2400, 1600)
        assertEquals(1600.0 / 2400.0, m.scale, 1e-9)
        assertEquals(720, m.imageW)
        assertEquals(1600, m.imageH)
    }

    @Test fun neverUpscales() {
        val m = CoordMapper(720, 1280, 1600)
        assertEquals(1.0, m.scale, 0.0)
        assertEquals(720, m.imageW)
        assertEquals(1280, m.imageH)
    }

    @Test fun imageToDeviceAndBack() {
        val m = CoordMapper(1080, 2400, 1600)
        assertEquals(540f, m.toDeviceX(360.0), 0.01f)
        assertEquals(1200f, m.toDeviceY(800.0), 0.01f)
        assertEquals(360, m.toImageX(540f))
        assertEquals(800, m.toImageY(1200f))
    }

    @Test fun clampsToScreen() {
        val m = CoordMapper(1080, 2400, 1600)
        assertEquals(0f, m.toDeviceX(-50.0), 0f)
        assertEquals(1079f, m.toDeviceX(99999.0), 0f)
        assertEquals(2399f, m.toDeviceY(99999.0), 0f)
    }

    @Test fun rotationRecomputes() {
        val portrait = CoordMapper(1080, 2400, 1600)
        val land = CoordMapper(2400, 1080, 1600)
        assertEquals(1600, land.imageW)
        assertEquals(720, land.imageH)
        assertEquals(portrait.scale, land.scale, 1e-9)
    }

    @Test fun smallMaxSide() {
        val m = CoordMapper(1080, 2400, 1080)
        assertEquals(486, m.imageW)
        assertEquals(1080, m.imageH)
        assertEquals("Coordinate space: 486x1080 (matches screenshot). Origin top-left.", m.description)
    }
}
