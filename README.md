# Áudio Livre Next

Nova edição independente da versão WebView. Usa GeckoView (motor Firefox), interface real de m.youtube.com, armazenamento de sessão local, uBlock Origin instalado via Mozilla Add-ons e serviço de mídia em primeiro plano. Base MIT: [GeckoFlux](https://github.com/VrajeshShah/GeckoFlux), revisão 22b0f35d5e5e6a53d1e2d6cc9a56a7ada8f7ffdb.

A compilação usa uma revisão fixa do projeto acima e aplica as personalizações em scripts/customize.py. O código original e sua licença são preservados na compilação.

## APK
Acesse Actions > Áudio Livre Next > execução desta ramificação > Artifacts > AudioLivre-Next-APK. O arquivo universal é assinado com chave de depuração do runner para teste; a assinatura pode mudar entre compilações, exigindo reinstalação. Android 8 ou superior.

## Primeiro uso
Abra o app, aguarde a instalação do uBlock Origin e use o botão de conta do próprio YouTube. Não digite senha em nenhum formulário criado pelo app: a autenticação deve ocorrer em accounts.google.com. O Google pode recusar a autenticação nesse navegador. O bloqueio de anúncios e a reprodução com tela desligada dependem de compatibilidade com o YouTube e Android; não há garantia de funcionamento permanente. Não é um app oficial do YouTube.

Os testes automatizados verificam código/compilação e assinatura; não substituem um teste de login, anúncios ou reprodução em aparelho real. Não envie logs de diagnóstico que contenham dados pessoais.
