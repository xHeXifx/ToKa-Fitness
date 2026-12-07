(function () {
    const STORAGE_KEY = "toka.accessibility";
    const TINTS = ["none", "cream", "sage"];

    const defaults = {
        largerText: false,
        readingFont: false,
        tint: "none"
    };

    function normalize(input) {
        const source = input && typeof input === "object" ? input : {};
        return {
            largerText: Boolean(source.largerText),
            readingFont: Boolean(source.readingFont),
            tint: TINTS.includes(source.tint) ? source.tint : defaults.tint
        };
    }

    function load() {
        try {
            return normalize(JSON.parse(localStorage.getItem(STORAGE_KEY)));
        } catch (_error) {
            return { ...defaults };
        }
    }

    function save(settings) {
        try {
            localStorage.setItem(STORAGE_KEY, JSON.stringify(settings));
        } catch (_error) {

        }
    }

    function apply(settings) {
        const root = document.documentElement;
        root.dataset.a11yLargerText = settings.largerText ? "on" : "off";
        root.dataset.a11yReadingFont = settings.readingFont ? "on" : "off";
        root.dataset.a11yTint = settings.tint;
    }

    let current = load();
    apply(current);

    function setSettings(partial) {
        current = normalize({ ...current, ...partial });
        save(current);
        apply(current);
        window.dispatchEvent(new CustomEvent("tokaAccessibilityChanged", { detail: { ...current } }));
        return { ...current };
    }

    window.tokaAccessibility = {
        getSettings: () => ({ ...current }),
        setSettings,
        resetSettings: () => setSettings({ ...defaults })
    };

    // Keep other open tabs in sync.
    window.addEventListener("storage", (event) => {
        if (event.key !== STORAGE_KEY) return;
        current = load();
        apply(current);
        window.dispatchEvent(new CustomEvent("tokaAccessibilityChanged", { detail: { ...current } }));
    });
})();
