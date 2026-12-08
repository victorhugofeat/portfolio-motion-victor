# Carrossel "Sem ideia pra postar? Faça isso."

## Legendas (4 versões)

**1. Completa**
Sabe aquele dia que você abre o Instagram, fica 20 minutos encarando a tela e fecha sem postar nada?
O problema quase nunca é falta de ideia. É procurar no lugar errado.
Eu parei de esperar a ideia cair do céu e comecei a voltar sempre pros mesmos 4 lugares. Funciona toda vez.
Salva esse post pra próxima vez que der branco 💜

**2. Engraçada**
Eu: "hoje vou postar"
Também eu, 40 minutos depois: rolando o feed dos outros procurando "inspiração" 🫠
Fica ligado que a ideia tava aí o tempo todo, só faltava cavar.

**3. CTA forte**
Para de começar do zero.
Tem post pronto escondido nos seus comentários, nos seus salvos e no que já deu certo.
Salva agora e me segue → @vhbom pra mais atalho de conteúdo toda semana.

**4. Curta**
Ideia não some, fica enterrada. Bora cavar? ⛏️

## Arquivos
- `out/slide_1.mp4` capa animada (loop de 6s) · `out/slide_1.png` versão estática
- `out/slide_2.png` … `out/slide_6.png`
- `out/slide_7.mp4` CTA animado · `out/slide_7.png` versão estática

## Como refazer
```
cd build && npm i && pip install opencv-python-headless numpy
python3 bg.py                                   # fundo de caverna + grão + poeira
node render_crystal.js "mode=cluster&seed=7&w=1400&h=1400&ry=0.4" ../assets/render/cluster_hero.png
node render_slides.js /tmp/frames 30 6          # camadas S/M/T de cada quadro
python3 compose.py /tmp/frames ../out           # liquid glass + cor + grão + MP4
```
Para trocar os cristais 3D por fotos do Magnific: salve o PNG recortado com o mesmo nome em `assets/render/` e rode os dois últimos comandos.
Para usar a Milligram Macro: coloque o arquivo em `assets/fonts/` e troque `--display` no topo de `build/slides.html`.
