// Beispiel: Einfaches Schild in deutscher Vollschrift (de-g1)
// Direkt in OpenSCAD öffnen (erfordert BOSL2 im OpenSCAD-Bibliothekspfad).

include <BOSL2/std.scad>
include <../de-g1.scad>
include <../braille.scad>

/* [Schild-Text] */
sign_text = "Hallo Welt!";
dot_style = "sphere"; // ["sphere", "cone", "cyl"]
dot_size = "small";   // ["small", "large"]

/* [Plattenmaße (mm)] */
plate_width = 100;
plate_height = 24;
plate_thickness = 3;
corner_radius = 3;

/* [Auflösung] */
$fn = 24;

cuboid(
    [plate_width, plate_height, plate_thickness],
    rounding = corner_radius,
    edges = "Z",
    anchor = BOTTOM
) {
    attach(TOP, BOTTOM)
        braille(sign_text, method = "de-g1", style = dot_style, size = dot_size);
}
