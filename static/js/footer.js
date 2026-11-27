class SiteFooter extends HTMLElement {
    connectedCallback() {
        this.innerHTML = `
            <footer class="site-footer" aria-label="Site footer">
                <p class="site-footer-brand">ToKa Fitness / Built around you.</p>
                <nav class="site-footer-nav" aria-label="Footer navigation">
                    <a href="/accessibility">Accessibility</a>
                    <a href="/privacy">Privacy</a>
                    <a href="/help">Help</a>
                </nav>
            </footer>
        `;
    }
}

customElements.define("site-footer", SiteFooter);