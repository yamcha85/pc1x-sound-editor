package it.giuseppe.pc1xcontrol.pc1x

import android.net.Uri
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class AndroidResearchProgramImporterTest {
    @Test fun unsupportedUriIsReported() {
        val resolver = InstrumentationRegistry.getInstrumentation().targetContext.contentResolver
        val result = AndroidResearchProgramImporter.read(resolver, Uri.parse("file:///not-opened.syx"))
        assertTrue(result is ResearchProgramImport.Result.Error)
    }
}
