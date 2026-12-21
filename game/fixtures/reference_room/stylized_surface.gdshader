// SPDX-License-Identifier: Apache-2.0
shader_type spatial;
render_mode diffuse_lambert, specular_disabled;

// Ordinary scene lighting is quantized into a small number of broad bands.
// This is an experiment in the project's own generic art direction.
uniform vec4 base_color : source_color = vec4(0.4, 0.7, 0.65, 1.0);
uniform sampler2D surface_pattern : source_color, filter_nearest;
uniform float shade_floor : hint_range(0.0, 1.0) = 0.35;
uniform float band_threshold : hint_range(0.0, 1.0) = 0.5;

void fragment() {
    ALBEDO = base_color.rgb * texture(surface_pattern, UV).rgb;
    ROUGHNESS = 1.0;
    SPECULAR = 0.0;
}

void light() {
    float incidence = max(dot(NORMAL, LIGHT), 0.0);
    float band = mix(shade_floor, 1.0, step(band_threshold, incidence));
    DIFFUSE_LIGHT += ALBEDO * LIGHT_COLOR * ATTENUATION * band / PI;
}
