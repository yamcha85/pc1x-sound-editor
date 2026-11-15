package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.*
import org.junit.Test

class SoundDesignBriefTest {
    @Test fun arbitraryReferenceProducesResearchOnlyJson() {
        val json = SoundDesignBrief("Warm \"pad\"\nwith motion", artist = "Someone", track = "A song", attack = "slow", aftertouch = "important").toJson()
        println("SCHEMA_VECTOR=" + json)
        assertTrue(json.contains("\"kind\":\"artist_and_track\""))
        assertTrue(json.contains("Warm \\\"pad\\\"\\nwith motion"))
        assertTrue(json.contains("Attack: slow"))
        assertTrue(json.contains("Aftertouch: important"))
        assertTrue(json.contains("\"installability\":\"research_only\""))
        assertTrue(json.contains("\"evidence\":\"described_only\""))
    }
    @Test fun emptyAndOversizedRequestsAreRejected() {
        assertThrows(IllegalArgumentException::class.java) { SoundDesignBrief("   ").toJson() }
        assertThrows(IllegalArgumentException::class.java) { SoundDesignBrief("x".repeat(3001)).toJson() }
    }
    @Test fun localAudioIsOnlyDescribed() {
        val json = SoundDesignBrief("A sound", localAudioDescription = "my recording").toJson()
        println("SCHEMA_VECTOR=" + json)
        assertTrue(json.contains("user_provided_local_audio"))
        assertTrue(json.contains("described_only"))
        assertFalse(json.contains("local_audio_analyzed"))
    }
}
