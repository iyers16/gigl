import { useState, useEffect } from "react"
import Login from "./Login"
import Dashboard from "./Dashboard"

export default function App() {
    const [token, setToken] = useState(() => localStorage.getItem("gigl_token"))
    const [data, setData] = useState(null)
    const [loading, setLoading] = useState(!!token)

    useEffect(() => {
        if (!token) { setLoading(false); return }
        fetch("http://localhost:5000/api/me", {
            headers: { Authorization: `Bearer ${token}` }
        })
            .then(r => r.ok ? r.json() : Promise.reject())
            .then(d => { setData(d); setLoading(false) })
            .catch(() => { localStorage.removeItem("gigl_token"); setToken(null); setLoading(false) })
    }, [token])

    function handleLogin(tok, snapshot) {
        localStorage.setItem("gigl_token", tok)
        setToken(tok)
        setData(snapshot)
    }

    function handleLogout() {
        fetch("http://localhost:5000/api/logout", {
            method: "POST",
            headers: { Authorization: `Bearer ${token}` }
        }).finally(() => {
            localStorage.removeItem("gigl_token")
            setToken(null)
            setData(null)
        })
    }

    if (loading) return (
        <div style={{
            minHeight: "100vh", display: "flex", alignItems: "center",
            justifyContent: "center", background: "#0a0a0f", color: "#e8e0d0",
            fontFamily: "'Courier New', monospace", fontSize: "13px", letterSpacing: "0.1em"
        }}>
            LOADING SESSION...
        </div>
    )

    if (!token || !data) return <Login onLogin={handleLogin} />
    return <Dashboard data={data} onLogout={handleLogout} />
}