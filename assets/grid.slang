// Logical pane size in xy, spacing and radius in zw. Independent of HiDPI.
float2 scaled = uv * params[0].xy;
float2 cell = scaled - params[0].z * floor(scaled / params[0].z) - 0.5 * params[0].z;
float d = length(cell);
float aa = max(0.18, 0.55 * params[0].x / size.x);
return float4(tint.rgb, tint.a * (1.0 - smoothstep(params[0].w - aa, params[0].w + aa, d)));
