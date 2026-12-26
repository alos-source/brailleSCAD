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

/* [Plattenmaße (mm)] */
plate_width = 90;
plate_height = 24;
plate_thickness = 3;
corner_radius = 3;

/* [Farben (Vorschau)] */
plate_color = "#1e3a5f";
dot_color = "white";

/* [Auflösung] */
$fn = 24;

recolor(plate_color)
cuboid(
    [plate_width, plate_height, plate_thickness],
    rounding = corner_radius,
    edges = "Z",
    anchor = BOTTOM
) {
    attach(TOP, BOTTOM)
        recolor(dot_color)
            braille(sign_text, method = "de-g1", style = dot_style, size = dot_size, use_caps = use_caps);
}
