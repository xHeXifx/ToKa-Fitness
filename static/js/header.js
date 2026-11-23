class Header extends HTMLElement {
    constructor() {
        super();

        const username = this.getAttribute('username') || 'Guest';
        const userId = this.getAttribute('user-id') || '';
        const isOwner = this.getAttribute('is-owner') === 'true';
        const profileUrl = username === 'Guest' ? '/login' : '/user/me';
        const logoutLink = username !== 'Guest'
            ? '<a href="/logout">Logout</a>'
            : '';

        this.innerHTML = `
            <header class="site-header">
                <h1>ToKa Fitness</h1>
                <nav class="site-nav" aria-label="Main navigation" data-user-id="${userId}" data-is-owner="${isOwner}">
                    <a href="${profileUrl}">${username}</a>
                    ${logoutLink}
                </nav>
            </header>
        `;
    }
}

customElements.define('site-header', Header);