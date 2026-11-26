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
                    <div class="plan-pill">
                        <a href="/settings/plan" class='inter-bold'>FREE PLAN</a>
                    </div>

                    <div class="userdrop-pill">
                        <a href="${profileUrl}">${username}</a>
                    </div>
                </nav>
            </header>
        `;
    }
}

/* Notes for header.js 
To avoid putting comments alll over the js i note here instead.

    - Move logoutLink from its own dedicated button into a dropdown when clicking username.
*/

customElements.define('site-header', Header);