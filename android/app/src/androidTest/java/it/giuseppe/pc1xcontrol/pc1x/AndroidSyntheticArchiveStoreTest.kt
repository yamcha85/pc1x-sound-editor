package it.giuseppe.pc1xcontrol.pc1x

import android.content.ContextWrapper
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/** Isolated app-cache directory: never touches the user's simulation archive. */
@RunWith(AndroidJUnit4::class)
class AndroidSyntheticArchiveStoreTest {
    @Test fun freshStoreInstanceRecoversSavedHistory() {
        val app = InstrumentationRegistry.getInstrumentation().targetContext
        val directory = File.createTempFile("synthetic-archive-test-", "", app.cacheDir)
        check(directory.delete() && directory.mkdir())
        val isolated = object : ContextWrapper(app) { override fun getNoBackupFilesDir(): File = directory }
        try {
            val first = SyntheticArchiveRepository(AndroidSyntheticArchiveStore(isolated))
            val history = SyntheticDraftHistory { 123 }; history.setSlot(0, 4); history.setSlot(1, 3); history.undo()
            first.save(history)
            val second = SyntheticArchiveRepository(AndroidSyntheticArchiveStore(isolated))
            val loaded = (second.load() as SyntheticArchiveRepository.Load.Found).history
            assertEquals(4, loaded.current.values[0]); assertTrue(loaded.canRedo)
            second.delete(); assertEquals(SyntheticArchiveRepository.Load.Missing, first.load())
        } finally { directory.deleteRecursively() }
    }
}
