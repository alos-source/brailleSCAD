// Beispiel: Einfaches Schild in deutscher Vollschrift (de-g1)
// Direkt in OpenSCAD öffnen (erfordert BOSL2 im OpenSCAD-Bibliothekspfad).

include <BOSL2/std.scad>
include <../de-g1.scad>
include <../braille.scad>

/* [Schild-Text] */
sign_text = "Hallo Welt!";
use_caps = false;     // Großschreibzeichen (4-6) auf kurzen Schildern meist weglassen
dot_style = "sphere"; // ["sphere", "cone", "cyl"]
dot_size = "small";   // ["small", "large"]

/* [Lesekerbe (Orientierung oben links)] */
orientation_notch = true;
notch_radius = 2.5;

/* [Parallele Schwarzschrift (Lateinische Buchstaben)] */
show_latin_text = true;
latin_text_size = 7;
latin_text_height = 0.8;
latin_font = "Liberation Sans:style=Bold";

/* [Plattenmaße (mm)] */
plate_width = 92;
plate_height = 24;
plate_thickness = 3;
corner_radius = 3;

/* [Farben (Vorschau)] */
plate_color = "#1e3a5f";
dot_color = "white";

/* [Auflösung] */
$fn = 24;

eff_plate_height = show_latin_text ? plate_height + latin_text_size + 6 : plate_height;
braille_y_offset = show_latin_text ? -(latin_text_size + 4) / 2 : 0;
latin_y_offset = show_latin_text ? plate_height / 2 - 2 : 0;

recolor(plate_color)
linear_extrude(height = plate_thickness)
    difference() {
        rect([plate_width, eff_plate_height], rounding = corner_radius);

        if (orientation_notch) {
            // Tastbare Lesekerbe an der oberen linken Kante
            translate([-plate_width / 2, eff_plate_height / 2 - corner_radius - notch_radius - 1.5])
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
        braille(sign_text, method = "de-g1", style = dot_style, size = dot_size, use_caps = use_caps, anchor = BOTTOM);
}
