#version 330

in vec2 v_uv;
out vec4 fragColor;

uniform float time;
uniform float horizon;

float hash(float n) {
    return fract(sin(n) * 43758.5453);
}

void main() {
    vec2 uv = v_uv;
    vec3 col = vec3(0.0);

    // pure black sky with tiny star dots
    if (uv.y > horizon + 0.05) {
        float sid = floor(uv.x * 350.0) + floor(uv.y * 350.0) * 350.0;
        float sv = hash(sid);
        if (sv > 0.998) {
            float tw = 0.5 + 0.5 * sin(time * 1.5 + sid);
            col = vec3(0.4, 0.4, 0.5) * tw;
        }
    }

    // === DOT-ART CITY ===
    float city_h = 0.18;
    float city_base = horizon - city_h;

    if (uv.y >= city_base && uv.y <= horizon) {
        float rel_y = (uv.y - city_base) / city_h;

        // building silhouette
        float building_h = 0.0;
        float bld_id = -1.0;
        float bld_local_x = 0.0;
        float bld_width = 0.0;

        float x_pos = 0.0;
        for (int i = 0; i < 45; i++) {
            float fi = float(i);
            float w = 0.008 + hash(fi * 3.1) * 0.025;
            float gap = hash(fi * 7.7 + 0.5) * 0.003 + 0.001;
            float x_start = x_pos + gap;
            float x_end = x_start + w;

            if (uv.x >= x_start && uv.x < x_end) {
                float h = hash(fi * 11.7 + 3.0);
                float center_boost = 1.0 - abs(fi - 22.0) / 22.0;

                if (h > 0.82) h = 0.6 + h * 0.35 + center_boost * 0.2;
                else if (h > 0.4) h = 0.2 + h * 0.4 + center_boost * 0.15;
                else h = 0.05 + h * 0.2;

                building_h = h;
                bld_id = fi;
                bld_local_x = (uv.x - x_start) / w;
                bld_width = w;
                break;
            }
            x_pos = x_end;
        }

        if (bld_id >= 0.0 && rel_y < building_h) {
            // building body stays black (col = 0)

            // building edge outline - thin bright line at top and sides
            if (rel_y > building_h - 0.008) {
                col = vec3(0.04, 0.04, 0.06);
            }
            if (bld_local_x < 0.04 || bld_local_x > 0.96) {
                col = vec3(0.025, 0.025, 0.04);
            }

            // tiny dot windows - very small, sparse
            float dot_grid_x = 1200.0;
            float dot_grid_y = 1200.0;
            float dx = fract(uv.x * dot_grid_x);
            float dy = fract((uv.y - city_base) * dot_grid_y);

            float dot_id = floor(uv.x * dot_grid_x) + floor((uv.y - city_base) * dot_grid_y) * dot_grid_x;

            // tiny bright dot (small center area)
            if (dx > 0.3 && dx < 0.6 && dy > 0.3 && dy < 0.6) {
                float lit = hash(dot_id + 500.0);

                // sparse: only ~30% lit
                if (lit > 0.7 && bld_local_x > 0.08 && bld_local_x < 0.92) {
                    float intensity = 0.15 + hash(dot_id * 1.3) * 0.2;

                    vec3 wcol;
                    float ct = hash(dot_id * 2.7);
                    if (ct < 0.6) wcol = vec3(1.0, 0.95, 0.8);  // warm white
                    else if (ct < 0.85) wcol = vec3(0.7, 0.8, 1.0);  // cool white
                    else wcol = vec3(1.0, 0.8, 0.5);  // warm yellow

                    // some flicker
                    if (hash(dot_id * 5.1) > 0.9)
                        intensity *= 0.5 + 0.5 * sin(time * 2.0 + dot_id);

                    col = wcol * intensity;
                }
            }

            // rooftop red blink on tallest buildings
            if (rel_y > building_h - 0.012 && building_h > 0.5) {
                if (bld_local_x > 0.45 && bld_local_x < 0.55) {
                    float blink = 0.5 + 0.5 * sin(time * 3.0 + bld_id * 2.0);
                    col += vec3(0.6, 0.05, 0.03) * blink * 0.4;
                }
            }
        }
    }

    // === BRIGHT HORIZON LINE (dotted) ===
    if (abs(uv.y - horizon) < 0.0015) {
        float hx = fract(uv.x * 300.0);
        if (hx > 0.2 && hx < 0.8) {
            col = vec3(0.12, 0.1, 0.06);
        }
    }

    // === BRIDGE with cable arches ===
    float bridge_y = horizon - 0.005;

    // bridge deck
    if (abs(uv.y - bridge_y) < 0.001 && uv.x > 0.08 && uv.x < 0.92) {
        float lx = fract(uv.x * 60.0);
        if (lx > 0.3 && lx < 0.7) {
            col = vec3(0.1, 0.09, 0.05);
        }
    }

    // cable arches (3 spans)
    for (int span = 0; span < 3; span++) {
        float span_center = 0.18 + float(span) * 0.28;
        float span_width = 0.12;
        float dx = uv.x - span_center;
        if (abs(dx) < span_width) {
            float norm_x = dx / span_width;
            float cable_y = bridge_y + 0.03 * (1.0 - norm_x * norm_x);
            if (abs(uv.y - cable_y) < 0.0012) {
                col = vec3(0.08, 0.07, 0.04);
                // dots on cable
                float cx = fract(uv.x * 100.0);
                if (cx > 0.4 && cx < 0.6) {
                    col = vec3(0.15, 0.13, 0.08);
                }
            }
        }
    }

    // === WATER (dark with subtle streaks) ===
    if (uv.y < horizon - 0.01) {
        float wd = (horizon - 0.01 - uv.y) / (horizon - 0.01);

        float wave = sin(uv.x * 50.0 + time * 0.8) * 0.003;

        // vertical streaky reflections
        float sid = floor((uv.x + wave) * 150.0);
        float slit = hash(sid + 2000.0);

        if (slit > 0.5) {
            float fade = (1.0 - wd) * 0.06;
            float shimmer = 0.3 + 0.7 * sin(uv.y * 250.0 + time * 2.5 + sid * 0.1);

            vec3 rc;
            float rct = hash(sid * 3.7);
            if (rct < 0.3) rc = vec3(1.0, 0.9, 0.6);
            else if (rct < 0.5) rc = vec3(0.5, 0.6, 1.0);
            else if (rct < 0.65) rc = vec3(0.9, 0.4, 0.8);  // purple/pink
            else if (rct < 0.8) rc = vec3(0.3, 0.9, 0.6);
            else rc = vec3(1.0, 0.6, 0.3);

            col += rc * fade * shimmer * (slit - 0.5);
        }
    }

    fragColor = vec4(col, 1.0);
}
