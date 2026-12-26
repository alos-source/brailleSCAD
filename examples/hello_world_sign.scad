// Example: Simple Braille sign ("Hello World!")
// Open directly in OpenSCAD (requires BOSL2 installed in your OpenSCAD library path).

include <BOSL2/std.scad>
include <../en-us-g2.scad>
include <../braille.scad>

/* [Sign Settings] */
sign_text = "Hello World!";
dot_style = "sphere"; // ["sphere", "cone", "cyl"]
dot_size = "small";   // ["small", "large"]

/* [Plate Dimensions (mm)] */
plate_width = 90;
plate_height = 24;
plate_thickness = 3;
corner_radius = 3;

/* [Colors (Preview)] */
plate_color = "#1e3a5f";
dot_color = "white";

/* [Resolution] */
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
            braille(sign_text, method = "en-us-g2", style = dot_style, size = dot_size);
}
