# ascii-cam

Webcam → ASCII art em tempo real no terminal. Python 3.11+, OpenCV + NumPy,
render ANSI puro (sem curses).

## Requisitos

- Python 3.11+
- Webcam (ou device de vídeo compatível com OpenCV)
- Terminal com suporte a ANSI (qualquer terminal moderno)
- Dependências instaladas via `pip install -e .` (opencv-python, numpy)

## Instalação

```bash
make install   # cria .venv e instala o pacote + dependências
```

## Uso

```bash
make run
# ou
.venv/bin/python -m ascii_cam
# ou entry point
.venv/bin/ascii-cam
```

### Opções

| Opção | Default | Descrição |
|-------|---------|-----------|
| `--device N` | `0` | índice do device de vídeo |
| `--cols N` | `120` | largura em colunas de caracteres |
| `--charset NAME` | `standard` | `standard` (` .:-=+*#%@`), `blocks` (`░▒▓█`), `binary` (`01`) |
| `--color` / `--no-color` | `--no-color` | cor ANSI 256 (cor média do bloco) |
| `--invert` | off | inverte mapeamento de brilho e fundo/letra |
| `--fps N` | `30` | limite de frames por segundo |

## Teclas

| Tecla | Ação |
|-------|------|
| `q` ou `ESC` | sair |
| `p` | pausar/retomar |
| `s` | salvar screenshot PNG (`ascii-cam-<timestamp>.png`) |

## Testes

```bash
make test   # pytest (sem câmera, CI-safe)
```