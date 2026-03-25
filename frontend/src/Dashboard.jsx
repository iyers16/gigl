import { useState } from "react"

const GRADE_COLOR = {
    "A+": "#4ade80", "A": "#4ade80", "A-": "#86efac",
    "B+": "#60a5fa", "B": "#60a5fa", "B-": "#93c5fd",
    "C+": "#facc15", "C": "#facc15", "C-": "#fde68a",
    "D+": "#fb923c", "D": "#fb923c", "D-": "#fdba74",
    "X": "#a78bfa", "P": "#a78bfa",
    "F": "#f87171", "R": "#6b7280",
}

function GradePill({ grade }) {
    return (
        <span className="grade-pill" style={{ background: (GRADE_COLOR[grade] || "#6b7280") + "22", color: GRADE_COLOR[grade] || "#6b7280", border: `1px solid ${(GRADE_COLOR[grade] || "#6b7280")}44` }}>
            {grade}
        </span>
    )
}

function StatCard({ value, label, accent }) {
    return (
        <div className="stat-card" style={{ borderColor: accent + "33" }}>
            <div className="stat-value" style={{ color: accent }}>{value}</div>
            <div className="stat-label">{label}</div>
        </div>
    )
}

function CourseRow({ course, dim }) {
    return (
        <div className={`course-row ${dim ? "course-row--dim" : ""}`}>
            <span className="course-code">{course.code}</span>
            <span className="course-title">{course.title}</span>
            <span className="course-credits">{course.credits} cr.</span>
            {course.grade && <GradePill grade={course.grade} />}
        </div>
    )
}

function UnlockedCard({ course }) {
    const hasCoreqs = course.coreqs?.length > 0
    const unmetCoreq = course.unmet_coreqs?.length > 0
    return (
        <div className="unlocked-card">
            <div className="unlocked-top">
                <span className="course-code">{course.code}</span>
                {course.credits_required > 0 && (
                    <span className="gate-badge">≥{course.credits_required} cr.</span>
                )}
            </div>
            <div className="unlocked-title">{course.title}</div>
            <div className="unlocked-meta">
                {course.prereqs?.length > 0 && (
                    <span className="meta-tag meta-tag--prereq">
                        PRE: {course.prereqs.join(", ")}
                    </span>
                )}
                {hasCoreqs && (
                    <span className={`meta-tag ${unmetCoreq ? "meta-tag--coreq-warn" : "meta-tag--coreq"}`}>
                        CO: {course.coreqs.join(", ")}{unmetCoreq ? " ⚠" : ""}
                    </span>
                )}
            </div>
        </div>
    )
}

function LockedCard({ course }) {
    const gateLock = course.issues?.find(i => i.type === "credit_gate")
    const prereqLock = course.issues?.find(i => i.type === "missing_prereqs")
    return (
        <div className="locked-card">
            <div className="locked-top">
                <span className="course-code course-code--dim">{course.code}</span>
                <span className="lock-icon">🔒</span>
            </div>
            <div className="locked-title">{course.title}</div>
            <div className="unlocked-meta">
                {prereqLock && (
                    <span className="meta-tag meta-tag--missing">
                        MANQUE: {prereqLock.courses.join(", ")}
                    </span>
                )}
                {gateLock && (
                    <span className="meta-tag meta-tag--gate">
                        {gateLock.have}/{gateLock.need} cr.
                    </span>
                )}
            </div>
        </div>
    )
}

export default function Dashboard({ data, onLogout }) {
    const [tab, setTab] = useState("completed")

    const totalProgram = 105 // Génie informatique requires 105 credits
    const pct = Math.min(100, Math.round((data.total_credits / totalProgram) * 100))

    const gradeMap = {}
    data.completed?.forEach(c => { gradeMap[c.code] = c.grade })

    return (
        <div className="dash-root">
            {/* ── Header ── */}
            <header className="dash-header">
                <div className="dash-header-left">
                    <div className="dash-logo">GIGL</div>
                    <div className="dash-matricule">{data.matricule}</div>
                </div>
                <div className="dash-header-right">
                    <span className="dash-fetched">
                        Mis à jour {new Date(data.fetched_at).toLocaleDateString("fr-CA")}
                    </span>
                    <button className="logout-btn" onClick={onLogout}>DÉCONNEXION</button>
                </div>
            </header>

            {/* ── Stats bar ── */}
            <section className="stats-bar">
                <StatCard value={data.total_credits} label="CRÉDITS COMPLÉTÉS" accent="#60a5fa" />
                <StatCard value={totalProgram} label="CRÉDITS REQUIS" accent="#6b7280" />
                <StatCard value={`${pct}%`} label="PROGRESSION" accent="#4ade80" />
                <StatCard value={data.completed?.length ?? 0} label="COURS COMPLÉTÉS" accent="#a78bfa" />
                <StatCard value={data.unlocked?.length ?? 0} label="COURS DISPONIBLES" accent="#facc15" />
                <StatCard value={data.locked?.length ?? 0} label="COURS VERROUILLÉS" accent="#f87171" />
            </section>

            {/* ── Progress bar ── */}
            <div className="prog-wrap">
                <div className="prog-bar">
                    <div className="prog-fill" style={{ width: `${pct}%` }} />
                    <div className="prog-label">{data.total_credits} / {totalProgram} crédits</div>
                </div>
            </div>

            {/* ── Tabs ── */}
            <nav className="tab-nav">
                {[
                    { key: "completed", label: `COMPLÉTÉS (${data.completed?.length ?? 0})` },
                    { key: "unlocked", label: `DISPONIBLES (${data.unlocked?.length ?? 0})` },
                    { key: "locked", label: `VERROUILLÉS (${data.locked?.length ?? 0})` },
                ].map(t => (
                    <button
                        key={t.key}
                        className={`tab-btn ${tab === t.key ? "tab-btn--active" : ""}`}
                        onClick={() => setTab(t.key)}
                    >
                        {t.label}
                    </button>
                ))}
            </nav>

            {/* ── Content ── */}
            <main className="dash-content">
                {tab === "completed" && (
                    <div className="course-list">
                        <div className="course-list-header">
                            <span>CODE</span><span>TITRE</span><span>CRÉDITS</span><span>NOTE</span>
                        </div>
                        {data.completed?.map(c => <CourseRow key={c.code} course={c} />)}
                    </div>
                )}

                {tab === "unlocked" && (
                    <>
                        <p className="tab-desc">
                            Ces cours sont disponibles — tous vos préalables sont satisfaits.
                            Les <strong>corequis (CO)</strong> doivent être suivis en même temps.
                        </p>
                        <div className="card-grid">
                            {data.unlocked?.map(c => <UnlockedCard key={c.code} course={c} />)}
                        </div>
                    </>
                )}

                {tab === "locked" && (
                    <>
                        <p className="tab-desc">
                            Ces cours nécessitent des cours préalables ou un seuil de crédits que vous n'avez pas encore atteint.
                        </p>
                        <div className="card-grid">
                            {data.locked?.map(c => <LockedCard key={c.code} course={c} />)}
                        </div>
                    </>
                )}
            </main>
        </div>
    )
}