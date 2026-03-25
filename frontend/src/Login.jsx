import { useState } from "react"

export default function Login({ onLogin }) {
    const [form, setForm] = useState({ code: "", nip: "", naissance: "" })
    const [error, setError] = useState("")
    const [loading, setLoading] = useState(false)
    const [step, setStep] = useState(0) // loading step for messaging

    const STEPS = [
        "CONNECTING TO POLYMTL...",
        "AUTHENTICATING CREDENTIALS...",
        "FETCHING BULLETIN PDF...",
        "PARSING COURSE RECORDS...",
        "BUILDING PREREQUISITE GRAPH...",
        "FINALIZING DASHBOARD...",
    ]

    async function handleSubmit(e) {
        e.preventDefault()
        setError("")
        setLoading(true)
        setStep(0)

        // Animate through steps while waiting
        const interval = setInterval(() => {
            setStep(s => Math.min(s + 1, STEPS.length - 1))
        }, 900)

        try {
            const res = await fetch("http://localhost:5000/api/login", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(form),
            })
            const json = await res.json()
            clearInterval(interval)
            if (!res.ok) { setError(json.error || "Login failed"); setLoading(false); return }
            onLogin(json.token, json.data)
        } catch {
            clearInterval(interval)
            setError("Could not reach server. Is the backend running?")
            setLoading(false)
        }
    }

    if (loading) return (
        <div className="loading-screen">
            <div className="loading-inner">
                <div className="loading-logo">GIGL</div>
                <div className="loading-subtitle">GÉNIE INFORMATIQUE GUIDE DE LECTURE</div>
                <div className="loading-bar-wrap">
                    <div className="loading-bar" style={{ width: `${((step + 1) / STEPS.length) * 100}%` }} />
                </div>
                <div className="loading-step">{STEPS[step]}</div>
                <div className="loading-dots">
                    <span /><span /><span />
                </div>
            </div>
        </div>
    )

    return (
        <div className="login-root">
            <div className="login-bg">
                {Array.from({ length: 18 }).map((_, i) => (
                    <div key={i} className="login-bg-line" style={{ animationDelay: `${i * 0.3}s` }} />
                ))}
            </div>

            <div className="login-card">
                <div className="login-header">
                    <div className="login-logo">GIGL</div>
                    <div className="login-tagline">POLYTECHNIQUE MONTRÉAL — DOSSIER ÉTUDIANT</div>
                </div>

                <form onSubmit={handleSubmit} className="login-form">
                    <div className="field-group">
                        <label className="field-label">CODE D'ACCÈS</label>
                        <input
                            className="field-input"
                            type="text"
                            autoComplete="username"
                            value={form.code}
                            onChange={e => setForm(f => ({ ...f, code: e.target.value }))}
                            placeholder="ex: jsmith"
                        />
                    </div>

                    <div className="field-group">
                        <label className="field-label">MOT DE PASSE</label>
                        <input
                            className="field-input"
                            type="password"
                            autoComplete="current-password"
                            value={form.nip}
                            onChange={e => setForm(f => ({ ...f, nip: e.target.value }))}
                            placeholder="••••••••"
                        />
                    </div>

                    <div className="field-group">
                        <label className="field-label">DATE DE NAISSANCE <span className="field-hint">(AAAAMMJJ)</span></label>
                        <input
                            className="field-input"
                            type="password"
                            autoComplete="off"
                            value={form.naissance}
                            onChange={e => setForm(f => ({ ...f, naissance: e.target.value }))}
                            placeholder="••••••••"
                            maxLength={8}
                        />
                    </div>

                    {error && <div className="login-error">⚠ {error}</div>}

                    <button className="login-btn" type="submit">
                        <span>ACCÉDER AU DOSSIER</span>
                        <span className="login-btn-arrow">→</span>
                    </button>
                </form>

                <div className="login-footer">
                    Vos identifiants ne sont pas stockés — ils servent uniquement à récupérer votre relevé.
                </div>
            </div>
        </div>
    )
}