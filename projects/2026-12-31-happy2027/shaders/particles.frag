#version 330

in vec3 v_color;
in float v_alpha;

out vec4 fragColor;

void main() {
    vec2 p = gl_PointCoord * 2.0 - 1.0;
    float d = dot(p, p);
    if (d > 1.0) discard;

    float glow = exp(-d * 2.0);
    float core = exp(-d * 6.0);
    float outer = exp(-d * 0.8);
    float brightness = max(v_color.r, max(v_color.g, v_color.b));
    float glow_scale = mix(1.0, 3.0, smoothstep(0.3, 0.8, brightness));
    vec3 col = v_color * (outer * 0.3 + glow * 1.2 + core * glow_scale);
    float a = v_alpha * max(glow, outer * 0.4);

    fragColor = vec4(col * a, a);
}
