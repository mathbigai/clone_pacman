# Pac-Man-like com Pygame

Um projeto base organizado para criar e editar fases facilmente usando arquivos de texto.

## Como rodar
```bash
pip install -r requirements.txt
python main.py
```
Use as setas do teclado para mover. Pressione `ESC` para voltar ao menu, `R` para reiniciar a fase.

## Estrutura
```
pacman_clone/
├─ main.py            # Entrada do app, loop principal e menu de fases
├─ settings.py        # Configurações globais (tamanho do tile, cores, velocidade, etc.)
├─ game.py            # Classe Game que gerencia estados, pontuação e transições
├─ tilemap.py         # Carrega o mapa ASCII, valida e fornece utilidades de grid
├─ maze.py            # Renderização do labirinto, pellets e colisões de parede
├─ player.py          # Jogador (controle, colisão e coleta)
├─ ghost.py           # Fantasmas (IA simples com BFS em grid; modo assustado)
├─ assets/
│   └─ fonts/         # Fonte padrão (usando sistema) ou pygame.font
└─ levels/            # Fases em arquivos .txt (ASCII)
    ├─ level1.txt
    └─ level2.txt
```
## Editando fases (super fácil)
Crie um arquivo `.txt` em `levels/` com a mesma largura em todas as linhas e use os caracteres:

- `#` Parede
- `.` Ponto (pellet)
- `o` Power pellet (deixa fantasmas assustados)
- `P` Posição inicial do jogador (1 por mapa)
- `G` Posição inicial de um fantasma (quantos quiser)
- ` ` Espaço vazio (corredor)

> Dica: mantenha bordas de parede para evitar saídas do mapa.

## Regras básicas
- Comer `.` dá 10 pontos; `o` dá 50 pontos e assusta os fantasmas por alguns segundos.
- Se um fantasma tocar o jogador fora do modo assustado, você perde uma vida.
- Coma todos os pellets para vencer a fase. Use `ESC` para voltar ao menu e escolher outra fase.

Bom jogo e boas fases! 🎮
