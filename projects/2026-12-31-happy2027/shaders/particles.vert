#version 330

in vec2 in_pos;
in vec3 in_color;
in float in_alpha;
in float in_size;

out vec3 v_color;
out float v_alpha;

uniform vec2 resolution;

void main() {
    vec2 ndc = (in_pos / resolution) * 2.0 - 1.0;
    gl_Position = vec4(ndc, 0.0, 1.0);
    gl_PointSize = in_size;
    v_color = in_color;
    v_alpha = in_alpha;
}
