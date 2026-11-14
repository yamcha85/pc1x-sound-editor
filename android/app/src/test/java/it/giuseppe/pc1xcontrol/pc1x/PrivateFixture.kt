package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assume.assumeTrue

/** Private instrument captures are deliberately absent from Git and CI. */
internal fun privateFixture(name: String): ByteArray {
    val stream = object {}.javaClass.getResourceAsStream("/pc1x-fixtures/$name")
    assumeTrue("Private PC1X fixture unavailable: $name", stream != null)
    return requireNotNull(stream).use { it.readBytes() }
}
