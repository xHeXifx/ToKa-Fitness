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

        const planPill = username !== 'Guest' // hides the FREE PLAN pill if the user isnt logged in.
            ? '<div class="plan-pill"><a href="/settings#plan" class="inter-bold">FREE PLAN</a></div>'
            : '';

        this.innerHTML = `
            <header class="site-header">
                <h1 style="display: flex; align-items: center;"><span style="font-size: 45px;">ToKa</span> <span style="margin-left: 15px; transform: translateY(5px);" class="inter-norm">Fitness</span></h1>
                <nav class="site-nav" aria-label="Main navigation" data-user-id="${userId}" data-is-owner="${isOwner}">
                    <a href='/help' style=" font-family: "Inter", sans-serif; font-optical-sizing: auto; font-style: normal; font-weight: normal;">Help & Support</a>
                
                    ${planPill}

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
        Logout link has been removed and its element is inside logoutLink variable
*/

customElements.define('site-header', Header);