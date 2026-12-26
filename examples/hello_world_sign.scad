// Example: Auto-sized Braille sign ("Hello World!")
// Open directly in OpenSCAD (requires BOSL2 installed in your OpenSCAD library path).

include <BOSL2/std.scad>
include <../en-us-g2.scad>
include <../braille.scad>

/* [Sign Settings] */
sign_text = "Hello World!";
dot_style = "sphere";  // ["sphere", "cone", "cyl"]
dot_size = "small";    // ["small", "large", "marburg"]
dot_height = 0.6;      // Dot height in mm (0.6 mm recommended for tactile signs)
max_chars = 24;        // Auto-wrap braille after N cells per line (0 = single line)
line_spacing = 10.0;   // Center-to-center line spacing in mm

/* [Orientation Notch (Lesekerbe)] */
orientation_notch = true;
notch_radius = 2.5;

/* [Parallel Latin Text] */
show_latin_text = true;
latin_text_size = 7;
latin_text_height = 0.6;
latin_font = "Liberation Sans:style=Bold";

/* [Mounting / Keychain] */
mounting_style = "none"; // ["none", "keychain_left", "keychain_top", "screw_holes"]
hole_diameter = 4.0;     // Keychain ring (~4-5 mm) or M3 screw (3.2 mm)

/* [Plate Dimensions (mm)] */
margin_x = 8;          // Left/right margin around braille
margin_y = 6;          // Top/bottom margin around content
plate_thickness = 1.6; // Slim adhesive-friendly plate (1.0 - 3.0 mm)
corner_radius = 3;

/* [Colors (Preview)] */
plate_color = "#1e3a5f";
dot_color = "white";

/* [Resolution] */
$fn = 24;

eff_max_chars = max_chars > 0 ? max_chars : undef;
wrapped_lines = braille_wrap(sign_text, max_chars = eff_max_chars, use_caps = true);
metrics = braille_metrics(
    sign_text,
    method = "en-us-g2",
    size = dot_size,
    dot_height = dot_height,
    max_chars = eff_max_chars,
    line_spacing = line_spacing
);
braille_w = metrics[0];
braille_h = metrics[1];

latin_line_step = latin_text_size * 1.35;
n_latin_lines = show_latin_text ? len(wrapped_lines) : 0;
latin_gap = show_latin_text ? 3 : 0;
latin_band_h = show_latin_text ? (n_latin_lines - 1) * latin_line_step + latin_text_size : 0;
max_latin_chars = max([for (ln = wrapped_lines) len(ln)]);
est_latin_w = show_latin_text ? max_latin_chars * latin_text_size * 0.68 : 0;
content_w = max(braille_w, est_latin_w);

left_hole_margin = (mounting_style == "screw_holes" || mounting_style == "keychain_left") ? hole_diameter + 5 : 0;
right_hole_margin = (mounting_style == "screw_holes") ? hole_diameter + 5 : 0;
notch_margin = orientation_notch ? notch_radius : 0;
plate_width = max(40, content_w + 2 * margin_x + notch_margin + left_hole_margin + right_hole_margin);
plate_height = braille_h + latin_gap + latin_band_h + 2 * margin_y;
content_x_offset = (left_hole_margin - right_hole_margin) / 2;
braille_y_offset = -(latin_band_h + latin_gap) / 2;
latin_top_y = (braille_h + latin_gap) / 2 + ((n_latin_lines - 1) / 2) * latin_line_step;

color(plate_color)
linear_extrude(height = plate_thickness)
    difference() {
        union() {
            rect([plate_width, plate_height], rounding = corner_radius);

            if (mounting_style == "keychain_top") {
                // Rounded hanging tab centered on the top edge
                tab_r = hole_diameter / 2 + 2.5;
                translate([0, plate_height / 2 + tab_r - 2])
                    circle(r = tab_r);
                translate([0, plate_height / 2 + (tab_r - 2) / 2])
                    rect([tab_r * 2, tab_r]);
            }
        }

        if (orientation_notch) {
            // Tactile orientation notch on the upper-left edge
            translate([-plate_width / 2, plate_height / 2 - corner_radius - notch_radius - 1.5])
                circle(r = notch_radius);
        }

        if (mounting_style == "screw_holes") {
            hole_x = plate_width / 2 - hole_diameter / 2 - 3.5;
            for (sx = [-1, 1])
                translate([sx * hole_x, 0])
                    circle(d = hole_diameter);
        } else if (mounting_style == "keychain_left") {
            hole_x = -plate_width / 2 + hole_diameter / 2 + 4.0;
            hole_y = orientation_notch ? -plate_height / 6 : 0;
            translate([hole_x, hole_y])
                circle(d = hole_diameter);
        } else if (mounting_style == "keychain_top") {
            tab_r = hole_diameter / 2 + 2.5;
            translate([0, plate_height / 2 + tab_r - 2])
                circle(d = hole_diameter);
        }
    }

up(plate_thickness)
right(content_x_offset)
recolor(dot_color) {
    if (show_latin_text) {
        for (i = [0 : len(wrapped_lines) - 1])
            back(latin_top_y - i * latin_line_step)
                text3d(
                    wrapped_lines[i],
                    h = latin_text_height,
                    size = latin_text_size,
                    font = latin_font,
                    anchor = BOTTOM
                );
    }

    back(braille_y_offset)
        braille(
            sign_text,
            method = "en-us-g2",
            style = dot_style,
            size = dot_size,
            dot_height = dot_height,
            max_chars = eff_max_chars,
            line_spacing = line_spacing,
            anchor = BOTTOM
        );
}
