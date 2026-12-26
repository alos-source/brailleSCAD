// Beispiel: Automatisch angepasstes Schild in deutscher Vollschrift (de-g1)
// Direkt in OpenSCAD öffnen (erfordert BOSL2 im OpenSCAD-Bibliothekspfad).

include <BOSL2/std.scad>
include <../de-g1.scad>
include <../braille.scad>

/* [Schild-Text] */
sign_text = "Hallo Welt!";
use_caps = false;      // Großschreibzeichen (4-6) auf kurzen Schildern meist weglassen
dot_style = "sphere";  // ["sphere", "cone", "cyl"]
dot_size = "small";    // ["small", "large"]
dot_height = 0.6;      // Punkthöhe in mm (DIN 32976 / Marburg Medium: 0.5-0.7 mm)
max_chars = 24;        // Automatischer Zeilenumbruch ab N Braille-Zellen (0 = einzeilig)
line_spacing = 10.0;   // Zeilenabstand Mitte-zu-Mitte in mm (DIN 32976: 10.0 mm)

/* [Lesekerbe (Orientierung oben links)] */
orientation_notch = true;
notch_radius = 2.5;

/* [Parallele Schwarzschrift (Lateinische Buchstaben)] */
show_latin_text = true;
latin_text_size = 7;
latin_text_height = 0.6;
latin_font = "Liberation Sans:style=Bold";

/* [Plattenmaße (mm)] */
margin_x = 8;          // Seitlicher Rand um die Brailleschrift
margin_y = 6;          // Oberer/unterer Rand
plate_thickness = 1.6; // Schlanke Klebeschild-Dicke (1.0 - 3.0 mm)
corner_radius = 3;

/* [Farben (Vorschau)] */
plate_color = "#1e3a5f";
dot_color = "white";

/* [Auflösung] */
$fn = 24;

eff_max_chars = max_chars > 0 ? max_chars : undef;
metrics = braille_metrics(
    sign_text,
    method = "de-g1",
    size = dot_size,
    use_caps = use_caps,
    dot_height = dot_height,
    max_chars = eff_max_chars,
    line_spacing = line_spacing
);
braille_w = metrics[0];
braille_h = metrics[1];

latin_band_h = show_latin_text ? latin_text_size + 5 : 0;
plate_width = max(40, braille_w + 2 * margin_x + (orientation_notch ? notch_radius : 0));
plate_height = braille_h + latin_band_h + 2 * margin_y;
braille_y_offset = -latin_band_h / 2;
latin_y_offset = braille_h / 2 + 2;

color(plate_color)
linear_extrude(height = plate_thickness)
    difference() {
        rect([plate_width, plate_height], rounding = corner_radius);

        if (orientation_notch) {
            // Tastbare Lesekerbe an der oberen linken Kante
            translate([-plate_width / 2, plate_height / 2 - corner_radius - notch_radius - 1.5])
                circle(r = notch_radius);
        }
    }

up(plate_thickness)
recolor(dot_color) {
    if (show_latin_text) {
        back(latin_y_offset)
            text3d(
                sign_text,
                h = latin_text_height,
                size = latin_text_size,
                font = latin_font,
                anchor = BOTTOM
            );
    }

    back(braille_y_offset)
        braille(
            sign_text,
            method = "de-g1",
            style = dot_style,
            size = dot_size,
            use_caps = use_caps,
            dot_height = dot_height,
            max_chars = eff_max_chars,
            line_spacing = line_spacing,
            anchor = BOTTOM
        );
}
