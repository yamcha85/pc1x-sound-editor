package it.giuseppe.pc1xcontrol.pc1x

/** TEST ONLY: fixture slots are not PC1X data and cannot serialize or transmit Programs. */
internal object SyntheticTypedEditor {
    sealed interface Value { data class Number(val value: Int) : Value; data class Choice(val id: String) : Value }
    sealed interface Type { data class Range(val min: Int, val max: Int) : Type; data class Enum(val choices: Map<String, Int>) : Type }
    data class ParameterDescriptor(val id: String, val slot: Int, val type: Type, val layer: Int,
        val algorithm: String = "FIXTURE", val os: String = "TEST_ONLY", val access: String = "TEST_ONLY",
        val dependency: Pair<String, Int>? = null)
    data class ProgramSnapshot(val revision: Long, val slots: List<Int>, val origin: String = "TEST_ONLY")
    data class EditCommand(val parameterId: String, val layer: Int, val value: Value, val expectedRevision: Long)
    data class Diff(val parameterId: String, val layer: Int, val before: Int, val after: Int)
    sealed interface Result {
        data class Preview(val command: EditCommand, val encoded: Int, val diff: Diff?) : Result
        data class Rejected(val reason: String) : Result
    }
    // A caller cannot supply capabilities, offsets, masks or real descriptors.
    private val descriptors = listOf(
        ParameterDescriptor("TEST_ONLY.level", 0, Type.Range(0, 9), 1),
        ParameterDescriptor("TEST_ONLY.mode", 1, Type.Enum(mapOf("off" to 0, "on" to 1, "alternate" to 2)), 1),
        ParameterDescriptor("TEST_ONLY.depth", 2, Type.Range(0, 9), 1, dependency = "TEST_ONLY.mode" to 1),
        ParameterDescriptor("TEST_ONLY.layer2", 3, Type.Range(0, 9), 2)
    ).associateBy { it.id }
    class EditSession {
        private val history = SyntheticDraftHistory()
        fun snapshot(): ProgramSnapshot = history.current.let { ProgramSnapshot(it.id, it.values.toList()) }
        fun savepoint(): Long = history.current.id
        fun undo(): Boolean = history.undo()
        fun redo(): Boolean = history.redo()
        fun rollback(revision: Long): Boolean = history.restore(revision)
        fun diff(a: Long, b: Long): List<Diff> = history.compare(a, b).map { d ->
            val desc = descriptors.values.single { it.slot == d.slot }; Diff(desc.id, desc.layer, d.before, d.after)
        }
        fun preview(command: EditCommand): Result {
            val desc = descriptors[command.parameterId] ?: return Result.Rejected("unknown_or_unverified_parameter")
            if (command.expectedRevision != history.current.id) return Result.Rejected("revision_conflict")
            if (command.layer != desc.layer) return Result.Rejected("layer_mismatch")
            if (desc.access != "TEST_ONLY" || desc.os != "TEST_ONLY" || desc.algorithm != "FIXTURE") return Result.Rejected("capability_denied")
            desc.dependency?.let { (id, required) ->
                val dep = descriptors[id] ?: return Result.Rejected("unknown_dependency")
                if (history.current.values[dep.slot] != required) return Result.Rejected("dependency_unsatisfied")
            }
            val encoded = when (val type = desc.type) {
                is Type.Range -> (command.value as? Value.Number)?.value?.takeIf { it in type.min..type.max }
                is Type.Enum -> (command.value as? Value.Choice)?.id?.let { type.choices[it] }
            } ?: return Result.Rejected("invalid_type_or_value")
            val before = history.current.values[desc.slot]
            return Result.Preview(command, encoded, if (before == encoded) null else Diff(desc.id, desc.layer, before, encoded))
        }
        fun apply(command: EditCommand): Result {
            val result = preview(command)
            if (result is Result.Preview && result.diff != null) history.setSlot(descriptors.getValue(command.parameterId).slot, result.encoded)
            return result
        }
    }
}
