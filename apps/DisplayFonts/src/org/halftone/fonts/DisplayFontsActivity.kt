// SPDX-FileCopyrightText: Halftone OS
// SPDX-License-Identifier: Apache-2.0

package org.halftone.fonts

import android.content.Intent
import android.graphics.Typeface
import android.os.Bundle
import android.provider.Settings
import android.text.SpannableString
import android.text.style.TypefaceSpan
import androidx.preference.Preference
import androidx.preference.PreferenceCategory
import androidx.preference.PreferenceFragmentCompat
import androidx.preference.PreferenceGroup
import com.android.settingslib.collapsingtoolbar.CollapsingToolbarBaseActivity
import com.android.settingslib.widget.SelectorWithWidgetPreference
import org.json.JSONException
import org.json.JSONObject

class DisplayFontsActivity : CollapsingToolbarBaseActivity() {
    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        if (state == null) {
            supportFragmentManager.beginTransaction()
                .replace(com.android.settingslib.collapsingtoolbar.R.id.content_frame, DisplayFontsFragment()).commit()
        }
    }
}

class DisplayFontsFragment : PreferenceFragmentCompat() {
    /** The family is what the names of its families in fonts_customization.xml begin with. */
    private class Font(val name: String, val overlay: String, headline: String, body: String) {
        // Read from the map, because names of the default font lead to the chosen one
        val headline = Typeface.getSystemFontMap()[headline]
        val body = Typeface.getSystemFontMap()[body]

        constructor(name: String, overlay: String, family: String) : this(name, overlay, "$family-headline-strong", "$family-body")
    }

    override fun onCreatePreferences(state: Bundle?, rootKey: String?) {
        val screen = preferenceManager.createPreferenceScreen(requireContext())
        preferenceScreen = screen
        val fonts = listOf(
            Font(getString(R.string.font_default), DEFAULT, "geist"),
            Font("Google Sans", "org.halftone.font.original", "google-sans-bold", "google-sans-text"),
            Font("Google Sans Flex", "org.halftone.font.googlesansflex", "google-sans-flex"),
            Font("Inter Tight", "org.halftone.font.intertight", "inter-tight"),
            Font("OnePlus Sans", "org.halftone.font.oneplussans", "oneplus-sans"),
        )
        val chosen = overlays().optString(CATEGORY).ifEmpty { DEFAULT }
        val rows = mutableMapOf<Font, SelectorWithWidgetPreference>()
        section(screen, R.string.section_fonts).apply {
            fonts.forEach { font ->
                addPreference(SelectorWithWidgetPreference(context).apply {
                    rows[font] = this
                    isPersistent = false
                    title = font.name.within(font.headline)
                    summary = getString(R.string.sample).within(font.body)
                    isChecked = font.overlay == chosen
                    setOnClickListener {
                        choose(font.overlay)
                        rows.forEach { (other, row) -> row.isChecked = other === font }
                    }
                })
            }
            addPreference(Preference(context).apply { setSummary(R.string.note); isSelectable = false })
        }
        section(screen, R.string.section_display).apply {
            link(R.string.text_size, "android.settings.TEXT_READING_SETTINGS")
            link(R.string.dark_theme, Settings.ACTION_DARK_THEME_SETTINGS)
        }
    }

    private fun section(screen: PreferenceGroup, title: Int) =
        PreferenceCategory(requireContext()).also { it.setTitle(title); screen.addPreference(it) }

    private fun PreferenceGroup.link(title: Int, action: String) =
        addPreference(Preference(context).apply { setTitle(title); intent = Intent(action) })

    private fun String.within(font: Typeface?): CharSequence =
        if (font == null) this else SpannableString(this).apply { setSpan(TypefaceSpan(font), 0, length, 0) }

    /** Also holds the colors and icon shape, which have to stay. */
    private fun overlays() = try {
        JSONObject(Settings.Secure.getString(requireContext().contentResolver, Settings.Secure.THEME_CUSTOMIZATION_OVERLAY_PACKAGES) ?: "{}")
    } catch (e: JSONException) { JSONObject() }

    /** SystemUI follows this setting and turns the overlay of the font on. */
    private fun choose(overlay: String) {
        val next = overlays()
        next.put(CATEGORY, overlay)
        Settings.Secure.putString(requireContext().contentResolver, Settings.Secure.THEME_CUSTOMIZATION_OVERLAY_PACKAGES, next.toString())
    }

    private companion object {
        const val CATEGORY = "android.theme.customization.font"
        /** Also used while nothing is chosen, see config_halftoneFont. */
        const val DEFAULT = "org.halftone.font.geist"
    }
}
