class Header extends HTMLElement {
    constructor() {
        super();

        const username = this.getAttribute('username') || 'Guest';
        const profileUrl = username === 'Guest' ? '/login' : '/user/me';

        this.innerHTML = `
            <header class="site-header">
                <h1>ToKa Fitness</h1>
                <nav class="site-nav" aria-label="Main navigation">
                    <a href="${profileUrl}">${username}</a>
                </nav>
            </header>
        `;
    }
}

customElements.define('site-header', Header);