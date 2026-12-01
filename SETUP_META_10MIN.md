# Guía Única de Activación (10 minutos, 1 sola vez, $0 costo)

Una vez completados estos 4 pasos, **nunca más tendrás que autorizar subidas ni tocar nada**: GitHub Actions generará y publicará automáticamente todos los días a las **20:30 hrs (SoloVende.cl)** y **21:00 hrs (MyPOS.cl)**.

---

## Paso 1: Confirmar las 2 cuentas separadas (5 min)
1. **Ítem 1 (`MyPOS.cl`):**
   - Crea (si no existe) la Página de Facebook **MyPOS.cl** y el Instagram **@mypos.cl** en modo **Cuenta Profesional → Empresa**.
   - Vincula `@mypos.cl` con la Página de Facebook **MyPOS.cl** (desde *Configuración → Cuentas vinculadas*).
2. **Ítem 2 (`SoloVende.cl`):**
   - Crea (si no existe) la Página de Facebook **SoloVende.cl** y el Instagram **@solovende.cl** en modo **Cuenta Profesional → Empresa**.
   - Vincula `@solovende.cl` con la Página de Facebook **SoloVende.cl**.

---

## Paso 2: Obtener los Tokens Permanentes en Meta (3 min)
1. Entra a [business.facebook.com](https://business.facebook.com) → **Configuración del negocio** → **Usuarios del sistema** → crea un usuario **Admin** (ej: `social-auto-bot`).
2. Asígnale activos: las **2 Páginas de Facebook** (`MyPOS.cl` y `SoloVende.cl`) y las **2 cuentas de Instagram** con control total.
3. Crea una app gratuita en [developers.facebook.com](https://developers.facebook.com) (tipo *Empresa*) con el producto **Instagram Graph API** y **Facebook Login for Business**.
4. En **Usuarios del sistema → Generar nuevo token** (sin vencimiento), marca estos permisos:
   - `instagram_basic`
   - `instagram_content_publish`
   - `pages_show_list`
   - `pages_read_engagement`
   - `pages_manage_posts`
5. Para sacar los 4 IDs (`FB_PAGE_ID` y `IG_USER_ID` de cada marca), abre en tu navegador:
   ```
   https://graph.facebook.com/v21.0/me/accounts?fields=id,name,access_token,instagram_business_account&access_token=TU_TOKEN
   ```
   Ahí verás directamente el `id` de cada Página (`FB_PAGE_ID`), su `access_token` de página (no vence) y el `instagram_business_account.id` (`IG_USER_ID`).

---

## Paso 3: Subir a GitHub y pegar los 6 Secrets (2 min)
1. Crea un repositorio **público** en GitHub llamado `social-auto-pos` *(debe ser público para que `raw.githubusercontent.com` sirva las imágenes gratis a Meta; tus tokens van en **Secrets**, totalmente privados y cifrados)*.
2. Sube esta carpeta al repositorio:
   ```powershell
   git init
   git add .
   git commit -m "feat: automatizacion diaria mypos.cl y solovende.cl"
   git branch -M main
   git remote add origin https://github.com/TU_USUARIO/social-auto-pos.git
   git push -u origin main
   ```
3. En GitHub ve a **Settings → Secrets and variables → Actions → New repository secret** y agrega estos **6 secrets**:
   - `MYPOS_IG_USER_ID`
   - `MYPOS_FB_PAGE_ID`
   - `MYPOS_ACCESS_TOKEN`
   - `SOLOVENDE_IG_USER_ID`
   - `SOLOVENDE_FB_PAGE_ID`
   - `SOLOVENDE_ACCESS_TOKEN`

¡Listo! Desde esa misma noche se publicará automáticamente todos los días a las **20:30 hrs (SoloVende.cl)** y **21:00 hrs (MyPOS.cl)**, sin que tu PC esté prendido ni pedirte jamás una autorización.

---

## Paso 4 (Opcional, $0 costo): DM automático con Link de Venta en Instagram
Para que cada persona que comente `GRATIS`, `OFFLINE`, `30DIAS` (SoloVende) o `CONTROL`, `IA`, `DEMO`, `PLAN` (MyPOS) reciba el link clickeable al instante por mensaje directo:
1. Crea una cuenta gratis en [manychat.com](https://manychat.com) (plan Free hasta 1.000 contactos).
2. Conecta `@solovende.cl` → Automatización **"Usuario comenta en cualquier publicación"** → Palabras: `GRATIS, OFFLINE, GANANCIA, PRECIO, CATALOGO, BOLETA, 30DIAS` → Respuesta DM: *"¡Hola! Aquí tienes tus 30 días GRATIS sin tarjeta en SoloVende.cl 👉 https://solovende.cl/?utm_source=instagram&utm_medium=dm"*
3. Conecta `@mypos.cl` → Palabras: `CONTROL, IA, STOCK, PLAN, DEMO, SUCURSAL, MYPOS` → Respuesta DM: *"¡Hola! Aquí puedes ver planes y activar MyPOS.cl 👉 https://mypos.cl/?utm_source=instagram&utm_medium=dm — o hablar directo por WhatsApp: https://wa.me/56949139266"*
