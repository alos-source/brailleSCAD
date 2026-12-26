// Example: Auto-sized Braille sign ("Hello World!")
// Open directly in OpenSCAD (requires BOSL2 installed in your OpenSCAD library path).

include <BOSL2/std.scad>
include <../en-us-g2.scad>
include <../braille.scad>

/* [Sign Settings] */
sign_text = "Hello World!";
dot_style = "sphere";  // ["sphere", "cone", "cyl"]
dot_size = "small";    // ["small", "large"]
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
            // Tactile orientation notch on the upper-left edge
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
            method = "en-us-g2",
            style = dot_style,
            size = dot_size,
            dot_height = dot_height,
            max_chars = eff_max_chars,
            line_spacing = line_spacing,
            anchor = BOTTOM
        );
}
