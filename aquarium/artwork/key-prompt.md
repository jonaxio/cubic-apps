# Black-key preparation

The first built-in imagegen outputs contained a printed checkerboard without alpha. The final source sheets are the `*-key.png` files, edited with the built-in imagegen tool, then cropped/resized/color-keyed and GIF-encoded by `tools/build_assets.py`.

Edit prompt (same for each of the five source sheets):

Edit this production sprite sheet. Preserve exactly all four animals, their anatomy, colors, positions, sizes, subtle textures, and four poses. Replace the entire white and grey checkerboard background with one perfectly uniform pure RGB black (#000000) background, including gaps between fins and tentacles. This is a black color-key asset for a small hardware display. Absolutely no checkerboard anywhere, no shadow, no gradients, no text. Keep delicate animal details visible against black, but no halos or glow around their outer boundaries. Keep the original square layout and four equal quadrants.
