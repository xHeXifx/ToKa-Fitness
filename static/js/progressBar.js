class ProgressBar extends HTMLElement {
    constructor() {
        super()
        this.render()
    }

    static get observedAttributes() {
        return ['min', 'max', 'progress']
    }

    attributeChangedCallback() {
        if (this.isConnected) {
            this.render()
        }
    }

    render() {
        const min = Number(this.getAttribute('min') ?? 0)
        const max = Number(this.getAttribute('max') ?? 100)
        const progress = Number(this.getAttribute('progress') ?? 0)

        function calcPerc(min, max, progress) {
            if (!Number.isFinite(min) || !Number.isFinite(max) ||
                !Number.isFinite(progress) || max === min) {
                return 0
            }

            return Math.min(100, Math.max(0, ((progress - min) / (max - min)) * 100))
        }

        const percentage = calcPerc(min, max, progress)

        this.innerHTML = `
            <div style="background-color: #E8ECE3; border-radius: 25px; overflow: hidden;">
                <div style="height: 10px; width:${percentage}%; background-color: #78936E; border-radius: 25px;"></div>
            </div>
        `
    }
}

customElements.define('progress-bar', ProgressBar);