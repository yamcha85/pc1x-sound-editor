package it.giuseppe.pc1xcontrol.pc1x

/** User-authored intent only: never a PC1X program, serializer, or MIDI command. */
data class SoundDesignBrief(
    val request: String, val artist: String = "", val track: String = "", val segment: String = "",
    val localAudioDescription: String = "", val character: String = "", val attack: String = "",
    val release: String = "", val brightness: String = "", val body: String = "", val effects: String = "",
    val aftertouch: String = "", val liveControls: String = "",
) {
    fun toJson(): String {
        require(request.isNotBlank() && request.length <= 3000) { "Describe the desired sound (1–3000 characters)." }
        fun quote(s: String): String = buildString {
            append('"')
            s.forEach { c -> when (c) {
                '"' -> append("\\\"")
                '\\' -> append("\\\\")
                '\n' -> append("\\n")
                '\r' -> append("\\r")
                '\t' -> append("\\t")
                else -> if (c.code < 32) append("\\u%04x".format(c.code)) else append(c)
            } }
            append('"')
        }
        val kind = when { localAudioDescription.isNotBlank() -> "user_provided_local_audio"; artist.isNotBlank() || track.isNotBlank() -> "artist_and_track"; else -> "description_only" }
        val notes = listOf("Character" to character, "Attack" to attack, "Release" to release, "Brightness" to brightness, "Body / distortion" to body, "Effects" to effects, "Aftertouch" to aftertouch, "Live controls" to liveControls).filter { it.second.isNotBlank() }.joinToString("; ") { "${it.first}: ${it.second}" }
        return """{"schema_version":"0.1","target_instrument":"Kurzweil PC1X internal sound engine","request_text":${quote(request)},"reference":{"kind":${quote(kind)},"artist":${quote(artist)},"track":${quote(track)},"segment":${quote(segment)},"evidence":"described_only","provenance":${quote(localAudioDescription)}},"characteristics":{"family":"unknown","notes":${quote(notes)}},"deliverable":{"format":"pc1x_sound_recipe","installability":"research_only","limitations":["Reference not analyzed; PC1X deep controls are unverified; no Program generated or sent."]}}"""
    }
}
