package it.giuseppe.pc1xcontrol.pc1x

import org.json.JSONObject

/** Strict grammar before org.json: no duplicate keys, extensions, trailing input or deep nesting. */
internal object StrictProposalJson {
    fun parse(input: String, maxChars: Int = 65536): JSONObject {
        require(input.length <= maxChars)
        val parser = Parser(input)
        parser.value(0); parser.ws(); require(parser.index == input.length)
        return JSONObject(input)
    }
    private class Parser(val s: String) {
        var index = 0
        fun ws() { while (index < s.length && s[index] in " \t\r\n") index++ }
        private fun take(c: Char): Boolean { ws(); if (index < s.length && s[index] == c) { index++; return true }; return false }
        fun value(depth: Int) {
            require(depth <= 32); ws(); require(index < s.length)
            when (s[index]) {
                '{' -> obj(depth + 1); '[' -> array(depth + 1); '"' -> string()
                't' -> literal("true"); 'f' -> literal("false"); 'n' -> literal("null")
                '-', in '0'..'9' -> number()
                else -> throw IllegalArgumentException("invalid JSON")
            }
        }
        private fun literal(v: String) { require(s.startsWith(v, index)); index += v.length }
        private fun obj(depth: Int) {
            require(take('{')); val names = mutableSetOf<String>(); if (take('}')) return
            do { ws(); require(index < s.length && s[index] == '"'); require(names.add(string())); require(take(':')); value(depth) } while (take(','))
            require(take('}'))
        }
        private fun array(depth: Int) { require(take('[')); if (take(']')) return; do { value(depth) } while (take(',')); require(take(']')) }
        private fun string(): String {
            require(s[index++] == '"'); val out = StringBuilder()
            while (index < s.length) {
                val c = s[index++]; if (c == '"') return out.toString(); require(c >= ' ')
                if (c != '\\') { out.append(c); continue }
                require(index < s.length)
                when (val escaped = s[index++]) {
                    '"', '\\', '/' -> out.append(escaped)
                    'b' -> out.append('\b'); 'f' -> out.append('\u000c'); 'n' -> out.append('\n'); 'r' -> out.append('\r'); 't' -> out.append('\t')
                    'u' -> { require(index + 4 <= s.length); val n = s.substring(index, index + 4).toIntOrNull(16) ?: throw IllegalArgumentException(); out.append(n.toChar()); index += 4 }
                    else -> throw IllegalArgumentException("invalid escape")
                }
            }
            throw IllegalArgumentException("unterminated string")
        }
        private fun number() {
            val start = index; if (s[index] == '-') index++
            require(index < s.length)
            if (s[index] == '0') index++ else { require(s[index] in '1'..'9'); while (index < s.length && s[index] in '0'..'9') index++ }
            if (index < s.length && s[index] == '.') { index++; val begin = index; while (index < s.length && s[index] in '0'..'9') index++; require(index > begin) }
            if (index < s.length && s[index] in "eE") { index++; if (index < s.length && s[index] in "+-") index++; val begin = index; while (index < s.length && s[index] in '0'..'9') index++; require(index > begin) }
            require(s.substring(start, index).toDoubleOrNull()?.isFinite() == true)
        }
    }
}
