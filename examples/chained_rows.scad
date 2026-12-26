// Example: Multi-line Braille on a vertical face (recommended orientation for FDM printing)
// Demonstrates chaining rows with BOSL2 attach() / position() and "cone" dots.

include <BOSL2/std.scad>
include <../en-us-g2.scad>
include <../braille.scad>

/* [Lines] */
line_1 = "Top line";
line_2 = "Middle line";
line_3 = "Last!";
dot_style = "cone"; // ["cone", "sphere", "cyl"]
dot_size = "small"; // ["small", "large"]

/* [Block Dimensions (mm)] */
block_width = 80;
block_depth = 14;
block_height = 40;

/* [Colors (Preview)] */
block_color = "#1e3a5f";
dot_color = "white";

/* [Resolution] */
$fn = 22;

recolor(block_color)
cuboid([block_width, block_depth, block_height], rounding = 2, edges = "Z", anchor = BOTTOM) {
    up(14)
        attach(FRONT)
            recolor(dot_color)
            braille(line_1, method = "en-us-g2", style = dot_style, size = dot_size, anchor = BOTTOM + BACK)
            position(FWD)
                braille(line_2, method = "en-us-g2", style = dot_style, size = dot_size, anchor = BACK)
            position(FWD)
                braille(line_3, method = "en-us-g2", style = dot_style, size = dot_size, anchor = BACK);
}
