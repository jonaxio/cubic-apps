# 角色立绘生成记录

2026-09-08，使用内置 imagegen 工具生成。小八参考用户提供的弹吉他图片，另两位沿用小八的画风。每位八姿态，4 列 × 2 行；黑底用于透明色键，不是最终屏幕背景。1024×512 索引 PNG 母版保留在本目录，设备资源由 `tools/build_sprites.py` 裁切、缩放与压缩生成。角色身体、面部、吉他、饭碗、小毯子均来自立绘，不由几何图元拼合。

## hachiware

```text
Use case: illustration-story
Asset type: production animation sprite sheet for a Chiikawa fan-art desktop pet, not a logo and not a UI mockup.
Input image: user's Hachiware guitar picture is the character identity and drawn line style reference. Create ONLY Hachiware, the white cat with soft blue two-lobed head cap and blue pointed ears, as recognizable in that reference.
Make a wide 2:1 sheet, exactly FOUR columns and TWO rows of equally sized square cells (8 separate complete full-body drawings). NO grid lines, labels, captions or text. GENUINELY TRANSPARENT background, no checkerboard painted in. Each character completely isolated, 10% empty margin inside every cell, identical character scale, baseline and front-facing viewpoint across all 8 cells.
Style: affectionate faithful Chiikawa anime/manga fan-art illustration, natural hand-drawn subtly irregular dark cocoa contour, rounded pear-shaped body with oversized soft cheeks, tiny paws, shiny oval eyes with white sparkle, small w-shaped mouth and peach cheeks with three short blush strokes, flat clean white fur, light muted sky blue cap. Organic drawn silhouette, NOT geometric primitive shapes, NOT a vector icon, NOT 3D. Clean flat colors, no cast shadows, no gradients, no background props.
Pose order left to right:
Top row: (1) standing calmly, front view, eyes open, small smile, paws beside belly; (2) same calm pose and silhouette but blinking with eyes closed; (3) waves its right paw sweetly; (4) joyful little hopping pose, feet lifted and arms out.
Bottom row: (5) holds a small tan acoustic guitar diagonally across chest, as in reference, one paw on neck and strumming paw above sound hole; (6) IDENTICAL guitar scene, guitar size and placement and body silhouette, change ONLY strumming paw to below sound hole and a happy singing mouth; (7) hugging both paws at chest, delighted closed eyes, rosy cheeks; (8) sitting and napping, closed eyes, tiny blue blanket over lower body, no bed.
Exactly eight distinct Hachiware drawings. Never add other characters. Preserve the guitar in cells 5 and 6. Each cell is equally sized and aligned. Make the artwork attractive enough to use as the final app characters, with the charming character fidelity of the reference. No flowers, ground, trees, lettering, musical notes, floating hearts or decorative sparkles outside characters.

Background correction:
Edit this exact eight-pose Hachiware sprite sheet. Change ONLY the background: replace the fake white/gray checkerboard with completely uniform, opaque, pure RGB BLACK (#000000). Preserve every character drawing, pose, position, colors, outlines, size, all eight cells and the 4-column x 2-row arrangement exactly. All the white interiors of the characters must remain white; only the external checkerboard background becomes pure black. This image will use black as a transparent color key in an embedded display, so there must be no gradients, glow, shadow or checkerboard in the black empty areas. Keep all existing drawings including both guitars unchanged. Output aspect ratio 2:1. Do not add text.
```

## usagi

```text
Use case: illustration-story
Asset type: finished eight-pose hand-drawn anime fan-art sprite sheet for an embedded Chiikawa desktop pet.
Input image is a STYLE AND GRID REFERENCE ONLY: match its gentle hand-drawn dark cocoa outlines, white eye sparkles, flat pastel colors, organic chubby silhouette and eight-cell composition. Replace Hachiware with the specified different character.
Output a wide 2:1 image containing exactly FOUR columns by TWO rows of equal square cells. Each cell contains ONE full-body character pose of the SAME character. Same character scale, centered within each cell, feet near the same baseline, 10 percent safe margin; nothing cropped, no overlap between cells.
BACKGROUND: uniform opaque PURE RGB BLACK #000000 everywhere outside the character, used as a hardware transparent color key. Absolutely no checkerboard, scenery, gradients, cast shadows, glow or ground. Keep all character interiors opaque. Line art is DARK BROWN, never pure black. No labels, numbers, text, hearts, notes or separate decorative effects.
Faithful charming Chiikawa anime/manga fan-art, expressive shiny oval eyes with two white highlights, tiny natural mouth and short blush hatching on pink cheeks. Organic ink illustration, not geometric primitives, not vector icons, not 3D.
Character: USAGI from Chiikawa: pale buttery yellow rabbit with long upright rounded ears with soft peach interiors, plump rounded body, tiny legs and paws, mischievous slightly spaced oval eyes, tiny w-mouth sometimes open showing a little tooth. All eight cells ONLY Usagi, NO cats or bears.
Top row left to right: (1) front-facing neutral mischievous smile, paws beside belly; (2) identical pose and silhouette, eyes closed for one blink; (3) waving one paw energetically; (4) exuberant little jump, feet raised, arms out, open happy mouth.
Bottom row left to right: (5) Usagi holds a small pale sage-green rice bowl close to belly in left paw; right paw holds brown chopsticks just above the white rice, mouth happily open; (6) same body and SAME rice bowl position and size, chopsticks raised to mouth with a little rice, closed smiling eyes while chewing; (7) both paws held lovingly at chest, joyful closed eyes; (8) sitting asleep under a small cream/yellow blanket, eyes closed, long ears relaxed but recognizable.
Keep the extraordinarily long Usagi ears intact in EVERY cell. The rice bowl and chopsticks must be clearly legible at small scale.
```

## chiikawa

```text
Use case: illustration-story
Asset type: finished eight-pose hand-drawn anime fan-art sprite sheet for an embedded Chiikawa desktop pet.
Input image is a STYLE AND GRID REFERENCE ONLY: match its gentle hand-drawn dark cocoa outlines, white eye sparkles, flat pastel colors, organic chubby silhouette and eight-cell composition. Replace Hachiware with the specified different character.
Output a wide 2:1 image containing exactly FOUR columns by TWO rows of equal square cells. Each cell contains ONE full-body character pose of the SAME character. Same character scale, centered within each cell, feet near the same baseline, 10 percent safe margin; nothing cropped, no overlap between cells.
BACKGROUND: uniform opaque PURE RGB BLACK #000000 everywhere outside the character, used as a hardware transparent color key. Absolutely no checkerboard, scenery, gradients, cast shadows, glow or ground. Keep all character interiors opaque. Line art is DARK BROWN, never pure black. No labels, numbers, text, hearts, notes or separate decorative effects.
Faithful charming Chiikawa anime/manga fan-art, expressive shiny oval eyes with two white highlights, tiny natural mouth and short blush hatching on pink cheeks. Organic ink illustration, not geometric primitives, not vector icons, not 3D.
Character: CHIIKAWA (the main white character) from Chiikawa: a tiny white plump hamster/bear-like creature with small ROUND ears with pale pink inner ears, oversized softly rounded cheeks, short pear-shaped body, little paws and feet, shiny oval black-brown eyes and small gently worried eyebrows, shy innocent expression, tiny soft w mouth. All eight cells ONLY Chiikawa, NO rabbits, blue caps or cats.
Top row left to right: (1) standing shyly, paws beside belly, sweet open-eyed expression; (2) identical standing pose and silhouette with eyes closed in a blink; (3) shyly waving one paw; (4) tiny happy hop, feet raised, paws spread, surprised delighted mouth.
Bottom row left to right: (5) holds a small golden round biscuit in both paws at chest, about to take a bite; (6) SAME position, half-eaten biscuit with a bite missing, happy closed eyes while chewing; (7) paws pressed together at chest, deeply happy expression and pink cheeks, gentle closed eyes; (8) sitting asleep under a pale pink blanket, tiny round ears and closed eyes visible, no bed.
Keep proportions and outlines consistent across all cells.
```

