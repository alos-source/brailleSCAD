// Example: Using Unicode Braille and raw numeric dot patterns
// Demonstrates method="unicode" and method="dots" side by side on a sample plate.

include <BOSL2/std.scad>
include <../en-us-g2.scad>
include <../braille.scad>

/* [Settings] */
unicode_text = "⠿⠺⠱ ⠞⠉⠀⠇";
dot_pattern = ["245", "145", "", "12", 134, 346, "1", "16"];
dot_size = "small"; // ["small", "large"]

/* [Colors (Preview)] */
plate_color = "#1e3a5f";
dot_color = "white";

/* [Resolution] */
$fn = 22;

recolor(plate_color)
cuboid([70, 32, 3], rounding = 3, edges = "Z", anchor = BOTTOM) {
    back(5)
        attach(TOP, BOTTOM)
            recolor(dot_color)
                braille(unicode_text, method = "unicode", style = "sphere", size = dot_size);
    fwd(5)
        attach(TOP, BOTTOM)
            recolor(dot_color)
                braille(dot_pattern, method = "dots", style = "cyl", size = dot_size);
}
