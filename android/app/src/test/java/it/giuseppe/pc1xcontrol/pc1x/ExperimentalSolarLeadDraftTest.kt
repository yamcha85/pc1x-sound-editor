package it.giuseppe.pc1xcontrol.pc1x

import it.giuseppe.pc1xcontrol.pc1x.ExperimentalSolarLeadDraft.Change
import org.junit.Assert.*
import org.junit.Test

class ExperimentalSolarLeadDraftTest {
    private fun original() = privateFixture("solar-user001-original.syx")

    @Test fun reconstructsPreviouslyObservedFramesWithoutMutatingSource() {
        val base = original()
        val copy = base.copyOf()
        assertArrayEquals(base, ExperimentalSolarLeadDraft.create(base, emptySet()).getOrThrow().frame)
        assertArrayEquals(ResearchKeymapProbe.generate(base).getOrThrow(),
            ExperimentalSolarLeadDraft.create(base, setOf(Change.SOURCE_LAYER1_177)).getOrThrow().frame)
        assertArrayEquals(ResearchAudibleFilterProbe.generate(base).getOrThrow(),
            ExperimentalSolarLeadDraft.create(base, setOf(Change.FILTER_OCTAVE_CANDIDATE)).getOrThrow().frame)
        assertArrayEquals(ResearchAudibleBatchProbe.generate(base).getOrThrow(),
            ExperimentalSolarLeadDraft.create(base, setOf(Change.ENV2_ATTACK_LEVEL, Change.ENV2_RELEASE_TIME,
                Change.FILTER_OCTAVE_CANDIDATE, Change.FILTER_VELOCITY_TRACK, Change.FILTER_SOURCE1_DEPTH,
                Change.FILTER_SOURCE2_MIN, Change.FILTER_SOURCE2_MAX, Change.RESONANCE_ZERO_CANDIDATE)).getOrThrow().frame)
        assertArrayEquals(copy, base)
    }

    @Test fun rejectsConflictsAndAnyUnverifiedBaseline() {
        val base = original()
        assertTrue(ExperimentalSolarLeadDraft.create(base, setOf(Change.FILTER_STEP, Change.FILTER_OCTAVE_CANDIDATE)).isFailure)
        assertTrue(ExperimentalSolarLeadDraft.create(base.copyOf().apply { this[100] = (this[100].toInt() xor 1).toByte() },
            setOf(Change.SOURCE_LAYER1_177)).isFailure)
    }

    @Test fun mixedChangesPreserveAllOtherDecodedBytes() {
        val base = original()
        val draft = ExperimentalSolarLeadDraft.create(base, setOf(Change.SOURCE_LAYER1_177, Change.FILTER_STEP)).getOrThrow()
        val before = ExperimentalProgramBodyDecoder.decode(base)!!
        val after = ExperimentalProgramBodyDecoder.decode(draft.frame)!!
        assertEquals(listOf(453, 474), before.indices.filter { before[it] != after[it] })
    }
}
