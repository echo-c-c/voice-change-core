import React, { useEffect, useMemo, useRef, useState } from "react";

type CheckStatus = {
    running: boolean;
    total: number;
    processed: number;
    percent: number;
    results: null | Array<{
        slot: number;
        name: string | null;
        modelFile: string | null;
        issues: string[];
        fixed: boolean;
        status: "ok" | "warning" | "error";
    }>;
};

export const ModelSelfCheckPage: React.FC = () => {
    const [status, setStatus] = useState<CheckStatus>({ running: false, total: 0, processed: 0, percent: 0, results: null });
    const [starting, setStarting] = useState(false);
    const timerRef = useRef<number | null>(null);

    const startCheck = async () => {
        if (status.running || starting) return;
        setStarting(true);
        try {
            const res = await fetch(`/api/v1/models/self-check/start`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ applyFix: true })
            });
            await res.json();
        } catch (e) {
            // ignore
        } finally {
            setStarting(false);
            pollStatus();
        }
    };

    const fetchStatus = async () => {
        try {
            const res = await fetch(`/api/v1/models/self-check/status`);
            const data = await res.json();
            if (data?.success && data?.data) {
                setStatus(data.data as CheckStatus);
            }
        } catch {}
    };

    const pollStatus = () => {
        if (timerRef.current) return;
        const tick = async () => {
            await fetchStatus();
            const running = status.running || starting || (status.results === null);
            if (running) {
                timerRef.current = window.setTimeout(tick, 800);
            } else {
                if (timerRef.current) {
                    window.clearTimeout(timerRef.current);
                    timerRef.current = null;
                }
            }
        };
        tick();
    };

    useEffect(() => {
        fetchStatus();
        return () => {
            if (timerRef.current) {
                window.clearTimeout(timerRef.current);
                timerRef.current = null;
            }
        };
    }, []);

    const progressBar = useMemo(() => {
        const percent = Math.min(100, Math.max(0, status.percent || 0));
        return (
            <div style={{ marginTop: 12 }}>
                <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6, color: "#A0A0A0", fontSize: 12 }}>
                    <span>进度</span>
                    <span>{status.processed}/{status.total}（{percent}%）</span>
                </div>
                <div style={{ width: "100%", height: 10, background: "#3A3A3A", borderRadius: 6, overflow: "hidden" }}>
                    <div style={{ width: `${percent}%`, height: "100%", background: "#3B82F6", transition: "width 200ms ease-out" }} />
                </div>
            </div>
        );
    }, [status]);

    const resultList = useMemo(() => {
        if (!status.results) return null;
        if (status.results.length === 0) {
            return <div style={{ color: "#A0A0A0", marginTop: 16 }}>未发现模型槽</div>;
        }
        return (
            <div style={{ marginTop: 16, display: "flex", flexDirection: "column", gap: 8 }}>
                {status.results.map((r, idx) => {
                    const color = r.status === "ok" ? "#10B981" : r.status === "warning" ? "#F59E0B" : "#EF4444";
                    const icon = r.status === "ok" ? "✅" : r.status === "warning" ? "⚠️" : "❌";
                    return (
                        <div key={idx} style={{ border: "1px solid #3A3A3A", borderRadius: 8, padding: 12, background: "#2D2D2D" }}>
                            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                                <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                                    <span>{icon}</span>
                                    <span style={{ color: "#E5E5E5", fontWeight: 600 }}>槽位 {r.slot}</span>
                                    <span style={{ color: "#E5E5E5" }}>{r.name || "(未命名)"}</span>
                                </div>
                                <div style={{ color }}>
                                    {r.status.toUpperCase()}{r.fixed ? " · 已自动修复" : ""}
                                </div>
                            </div>
                            <div style={{ color: "#A0A0A0", fontSize: 12, marginTop: 6 }}>文件：{r.modelFile}</div>
                            {r.issues && r.issues.length > 0 && (
                                <div style={{ marginTop: 8, color: "#E5E5E5" }}>
                                    {r.issues.map((iss, i) => (
                                        <div key={i} style={{ fontSize: 12 }}>· {iss}</div>
                                    ))}
                                </div>
                            )}
                        </div>
                    );
                })}
            </div>
        );
    }, [status.results]);

    return (
        <div className="page-container">
            <div className="page-header">
                <h2>模型自检</h2>
                <div className="actions">
                    <button
                        className="modern-button"
                        onClick={startCheck}
                        disabled={status.running || starting}
                        style={{ minWidth: 120 }}
                    >
                        {status.running || starting ? "自检中..." : "开始自检"}
                    </button>
                </div>
            </div>

            {progressBar}
            {resultList}
        </div>
    );
};

