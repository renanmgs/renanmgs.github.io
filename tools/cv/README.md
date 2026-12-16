# CVs em PDF

Os 4 CVs de `assets/` saem dos HTMLs desta pasta. O visual é o mesmo para todos e fica em `cv.css`.

| HTML | PDF gerado |
| --- | --- |
| `gamedev-en.html` | `assets/Renan_Macedo_GameDev_CV_EN.pdf` (o botão "Download CV" do site) |
| `international-en.html` | `assets/Renan_Macedo_CV_International.pdf` |
| `pt-br.html` | `assets/Renan_Macedo_CV_PTBR.pdf` |
| `flutter-en.html` | `assets/Renan_Macedo_Flutter_CV_EN.pdf` |

## Atualizar um CV

1. Edite o texto no HTML. Cada `<section class="page">` é uma folha A4.
2. Rode na raiz do repositório (precisa do Chrome ou do Edge instalado):

   ```powershell
   python tools/cv/build_cv.py
   ```

   Para gerar só um: `python tools/cv/build_cv.py pt-br.html`.

3. O script avisa quando o PDF passa de 2 páginas ou quando o texto encosta no rodapé. Nesse caso, encurte
   um texto ou passe uma seção para a página 2.
4. Abra o PDF para conferir e faça o commit do HTML e do PDF juntos.

Para ver o CV sem gerar o PDF, abra o HTML no navegador: as páginas aparecem como folhas A4.
