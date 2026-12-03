class Sidebar extends HTMLElement {
    constructor() {
        super()

        const pageNum = this.getAttribute("pageNum");

        console.log(pageNum)

        let oneActive = '';
        let twoActive = '';
        let threeActive = '';
        let fourActive = '';
        let fiveActive = '';

        switch (pageNum) {
            case "1":
                oneActive = 'active';
                break;
            case "2":
                twoActive = 'active';
                break;
            case "3":
                threeActive = 'active';
                break;
            case "4":
                fourActive = 'active';
                break;
            case "5":
                fiveActive = 'active';
                break;
            default:
                break;
        }

        this.innerHTML = `<aside class="sidebar">
            <p class="sidebar-label">Your space</p>
            <nav class="sidebar-nav" aria-label="Your space">
                <a class="sidebar-link ${oneActive}" href="/"><span class="number">01</span><span>Overview</span></a>
                <a class="sidebar-link ${twoActive}" href="/plans"><span class="number">02</span><span>My plans</span></a>
                <a class="sidebar-link ${threeActive}" href="/community"><span class="number">03</span><span>Community</span></a>
                <a class="sidebar-link ${fourActive}" href="/settings#accessibility"><span class="number">04</span><span>Accessibility</span></a>
                <a class="sidebar-link ${fiveActive}" href="/settings#plan"><span class="number">05</span><span>Membership</span></a>
            </nav>
            <div class="sidebar-bottom">
                <div class="sidebar-promo">
                    <strong>Lorem ipsum dolor sit amet.</strong>
                    <p>Lorem ipsum dolor sit amet.</p>
                </div>
                <div class="sidebar-meta">
                    <a href="/legal/privacy">Privacy & data</a>
                    <a href="/legal/guidelines">Community guidelines</a>
                </div>
            </div>
        </aside>`
    }
}

customElements.define('site-sidebar', Sidebar);