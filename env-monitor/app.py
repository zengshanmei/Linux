# -*- coding: utf-8 -*-
from flask import Flask, jsonify, render_template_string, request, session, redirect, url_for
from flask_cors import CORS
import os
import pymysql
from datetime import datetime, timedelta

app = Flask(__name__)
CORS(app)
app.secret_key = 'env-monitor-secret-key-2026'
app.permanent_session_lifetime = timedelta(minutes=30)

DB_CONFIG = {
    'host': os.environ.get('DB_HOST', '127.0.0.1'),
    'port': 3306,
    'user': 'envuser',
    'password': 'envpass123',
    'database': 'env_monitor',
    'charset': 'utf8mb4'
}

def get_db():
    return pymysql.connect(**DB_CONFIG)

def is_logged_in():
    return 'username' in session

@app.route('/health')
def health():
    return jsonify({
        'status': 'ok',
        'service': 'env-monitor',
        'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })

LOGIN_PAGE = r"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>登录 · 环境监测平台</title>
<style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    :root {
        --cyan: #22d3ee; --violet: #a78bfa; --pink: #fb7185;
        --lime: #a3e635; --txt: #eaf0ff; --muted: #8b96b8;
    }
    html, body { height: 100%; }
    body {
        font-family: "Segoe UI", "Microsoft YaHei", "PingFang SC", system-ui, sans-serif;
        color: var(--txt); background: #060913; overflow-x: hidden;
        display: flex; align-items: center; justify-content: center; padding: 24px;
        -webkit-font-smoothing: antialiased;
    }
    .bg {
        position: fixed; inset: 0; z-index: -1; overflow: hidden;
        background:
            radial-gradient(1100px 700px at 10% -10%, rgba(34,211,238,.20), transparent 55%),
            radial-gradient(900px 700px at 92% 0%, rgba(167,139,250,.22), transparent 55%),
            radial-gradient(1000px 900px at 50% 118%, rgba(251,113,133,.14), transparent 55%),
            #060913;
    }
    .bg .grid {
        position: absolute; inset: -40%;
        background-image:
            linear-gradient(rgba(255,255,255,.035) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255,255,255,.035) 1px, transparent 1px);
        background-size: 64px 64px;
        -webkit-mask-image: radial-gradient(circle at 50% 42%, #000 0%, transparent 72%);
        mask-image: radial-gradient(circle at 50% 42%, #000 0%, transparent 72%);
        transform: perspective(600px) rotateX(12deg);
    }
    .blob { position: absolute; border-radius: 50%; filter: blur(85px); opacity: .5; animation: float 18s ease-in-out infinite; }
    .b1 { width: 400px; height: 400px; background: #0891b2; left: -8%; top: -12%; }
    .b2 { width: 380px; height: 380px; background: #7c3aed; right: -8%; top: 2%; animation-delay: -6s; }
    .b3 { width: 340px; height: 340px; background: #db2777; left: 36%; bottom: -16%; animation-delay: -11s; opacity: .32; }
    @keyframes float {
        0%, 100% { transform: translate3d(0,0,0) scale(1); }
        50% { transform: translate3d(28px,-26px,0) scale(1.08); }
    }
    .wrap {
        width: 100%; max-width: 1120px; display: grid;
        grid-template-columns: 1.05fr .95fr; gap: 60px; align-items: center;
    }
    /* ---------- 左侧品牌区 ---------- */
    .brand-line { display: flex; align-items: center; gap: 12px; }
    .logo {
        width: 46px; height: 46px; border-radius: 14px; display: grid; place-items: center;
        background: linear-gradient(135deg, #22d3ee, #a78bfa 60%, #fb7185);
        color: #051220; box-shadow: 0 12px 32px rgba(34,211,238,.35);
        position: relative;
    }
    .logo::after {
        content: ''; position: absolute; inset: -6px; border-radius: 18px;
        border: 1px solid rgba(34,211,238,.25); animation: halo 3s ease-in-out infinite;
    }
    @keyframes halo { 0%,100% { opacity:.4; transform:scale(1); } 50% { opacity:.9; transform:scale(1.06); } }
    .brand-line b { font-size: 15px; letter-spacing: 3px; font-weight: 600; }
    .brand-line span { font-size: 11px; color: var(--muted); letter-spacing: 2px; display: block; margin-top: 3px; }
    .intro h1 { font-size: 44px; line-height: 1.24; margin: 30px 0 16px; letter-spacing: .5px; }
    .grad {
        background: linear-gradient(90deg, #22d3ee, #a78bfa 55%, #fb7185);
        -webkit-background-clip: text; background-clip: text; color: transparent;
    }
    .lead { color: #94a3c4; font-size: 15px; line-height: 1.9; max-width: 470px; }
    /* 迷你演示图 */
    .preview {
        margin-top: 28px; border-radius: 18px; padding: 14px 18px 12px;
        background: linear-gradient(160deg, rgba(255,255,255,.08), rgba(255,255,255,.02));
        border: 1px solid rgba(255,255,255,.10); backdrop-filter: blur(16px) saturate(140%);
        box-shadow: 0 24px 50px -28px rgba(0,0,0,.8); max-width: 480px;
    }
    .preview-head {
        display: flex; align-items: center; gap: 8px; font-size: 12px; color: #9fb0d6;
        letter-spacing: .5px;
    }
    .preview-head b { margin-left: auto; color: #d8f7ff; font-size: 13px; font-weight: 600; }
    .live-dot {
        width: 7px; height: 7px; border-radius: 50%; background: #34d399;
        box-shadow: 0 0 0 0 rgba(52,211,153,.6); animation: ping 2s infinite;
    }
    @keyframes ping {
        0% { box-shadow: 0 0 0 0 rgba(52,211,153,.55); }
        70% { box-shadow: 0 0 0 9px rgba(52,211,153,0); }
        100% { box-shadow: 0 0 0 0 rgba(52,211,153,0); }
    }
    .preview svg { width: 100%; height: 108px; display: block; margin-top: 8px; }
    .chart-path {
        fill: none; stroke: #22d3ee; stroke-width: 2.4; stroke-linecap: round;
        stroke-dasharray: 1200; stroke-dashoffset: 1200;
        animation: draw 2.4s ease-out forwards;
        filter: drop-shadow(0 0 6px rgba(34,211,238,.55));
    }
    .chart-path2 {
        fill: none; stroke: #a3e635; stroke-width: 1.6; stroke-linecap: round; opacity: .85;
        stroke-dasharray: 6 7; animation: fadein 1.6s ease .9s forwards; opacity: 0;
    }
    @keyframes draw { to { stroke-dashoffset: 0; } }
    @keyframes fadein { to { opacity: .85; } }
    .preview-foot {
        display: flex; gap: 16px; font-size: 11px; color: #7f8db3; margin-top: 2px;
    }
    .preview-foot i { width: 10px; height: 3px; border-radius: 2px; display: inline-block; margin-right: 5px; vertical-align: 2px; }
    /* 特性列表 */
    .features { list-style: none; margin-top: 24px; display: grid; grid-template-columns: 1fr 1fr; gap: 10px 18px; }
    .features li { font-size: 13px; color: #a7b4d4; display: flex; align-items: center; gap: 9px; }
    .features i {
        width: 7px; height: 7px; border-radius: 2px; display: inline-block; transform: rotate(45deg);
        background: linear-gradient(135deg, #22d3ee, #a78bfa);
        box-shadow: 0 0 10px rgba(34,211,238,.6);
    }
    /* ---------- 右侧登录卡 ---------- */
    .panel { width: 100%; max-width: 430px; justify-self: end; }
    .card {
        position: relative; border-radius: 24px; padding: 34px 32px 28px;
        background: linear-gradient(160deg, rgba(17,24,48,.86), rgba(12,17,36,.72));
        border: 1px solid rgba(255,255,255,.12);
        backdrop-filter: blur(24px) saturate(150%);
        box-shadow: 0 40px 80px -40px rgba(0,0,0,.95), inset 0 1px 0 rgba(255,255,255,.10);
    }
    .card::before {
        content: ''; position: absolute; inset: 0; border-radius: 24px; pointer-events: none;
        background: radial-gradient(400px 180px at 20% -10%, rgba(34,211,238,.16), transparent 70%);
    }
    .card h2 { font-size: 24px; letter-spacing: .5px; }
    .card .sub { color: var(--muted); font-size: 13px; margin: 8px 0 22px; }
    .tabs { display: flex; gap: 6px; padding: 5px; border-radius: 13px; background: rgba(255,255,255,.05); margin-bottom: 22px; }
    .tabs button {
        flex: 1; padding: 10px; border: none; cursor: pointer; border-radius: 9px;
        background: transparent; color: #8b96b8; font-size: 14px; transition: .25s;
        font-family: inherit;
    }
    .tabs button.active {
        background: linear-gradient(135deg, rgba(34,211,238,.20), rgba(167,139,250,.22));
        color: #eaf0ff; box-shadow: inset 0 0 0 1px rgba(255,255,255,.12);
    }
    .field { position: relative; display: block; margin-bottom: 16px; }
    .field input {
        width: 100%; padding: 18px 44px 14px 44px; border-radius: 14px; font-size: 15px;
        border: 1px solid rgba(255,255,255,.12); background: rgba(255,255,255,.045);
        color: #eaf0ff; font-family: inherit; transition: .25s;
    }
    .field input:focus {
        outline: none; border-color: rgba(34,211,238,.65); background: rgba(34,211,238,.06);
        box-shadow: 0 0 0 4px rgba(34,211,238,.10);
    }
    .field .fi {
        position: absolute; left: 15px; top: 50%; transform: translateY(-50%);
        color: #6f7da3; display: flex; pointer-events: none;
    }
    .field input:focus ~ .fi { color: #67e8f9; }
    .field .fl {
        position: absolute; left: 44px; top: 50%; transform: translateY(-50%);
        color: #7e8bb0; font-size: 14px; pointer-events: none; transition: .18s;
        background: transparent; padding: 0 3px;
    }
    .field input:focus ~ .fl,
    .field input:not(:placeholder-shown) ~ .fl {
        top: 7px; transform: none; font-size: 10.5px; color: #67e8f9; letter-spacing: .5px;
    }
    .eye {
        position: absolute; right: 10px; top: 50%; transform: translateY(-50%);
        width: 32px; height: 32px; border: none; background: transparent; cursor: pointer;
        color: #7e8bb0; display: grid; place-items: center; border-radius: 8px;
    }
    .eye:hover { color: #67e8f9; background: rgba(255,255,255,.05); }
    .btn {
        position: relative; width: 100%; padding: 14px; margin-top: 4px; border: none;
        border-radius: 14px; cursor: pointer; overflow: hidden; color: #fff;
        font-size: 15px; font-weight: 600; letter-spacing: 3px; font-family: inherit;
        background: linear-gradient(120deg, #06b6d4, #8b5cf6 58%, #ec4899);
        box-shadow: 0 14px 34px -10px rgba(139,92,246,.7);
        transition: transform .2s, box-shadow .25s, opacity .2s;
    }
    .btn:hover { transform: translateY(-1px); box-shadow: 0 18px 40px -10px rgba(139,92,246,.85); }
    .btn:active { transform: translateY(0); }
    .btn:disabled { opacity: .75; cursor: not-allowed; }
    .btn::after {
        content: ''; position: absolute; top: 0; left: -140%; width: 55%; height: 100%;
        background: linear-gradient(100deg, transparent, rgba(255,255,255,.45), transparent);
        transform: skewX(-20deg); animation: shine 3.6s infinite;
    }
    @keyframes shine { 0% { left: -140%; } 45% { left: 150%; } 100% { left: 150%; } }
    .msg { min-height: 20px; margin-top: 14px; font-size: 13px; text-align: center; }
    .error { color: #fb7185; }
    .success { color: #4ade80; }
    .spinner {
        width: 15px; height: 15px; border-radius: 50%; display: inline-block;
        border: 2px solid rgba(255,255,255,.35); border-top-color: #fff;
        animation: spin .7s linear infinite; margin-right: 8px; vertical-align: -3px;
    }
    @keyframes spin { to { transform: rotate(360deg); } }
    @keyframes shake {
        0%, 100% { transform: translateX(0); }
        20%, 60% { transform: translateX(-8px); }
        40%, 80% { transform: translateX(8px); }
    }
    .shake { animation: shake .45s ease; }
    .hint { text-align: center; color: #5f6c8f; font-size: 11.5px; letter-spacing: 1px; margin-top: 16px; }
    @media (max-width: 900px) {
        .wrap { grid-template-columns: 1fr; gap: 28px; max-width: 440px; }
        .intro h1 { font-size: 32px; margin-top: 22px; }
        .preview, .features, .lead { display: none; }
        .panel { justify-self: center; }
    }
</style>
</head>
<body>
<div class="bg">
    <div class="blob b1"></div>
    <div class="blob b2"></div>
    <div class="blob b3"></div>
    <div class="grid"></div>
</div>

<main class="wrap">
    <section class="intro">
        <div class="brand-line">
            <div class="logo">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M10 13.6V5a2 2 0 1 1 4 0v8.6a4 4 0 1 1-4 0z"/>
                    <path d="M12 9v6"/>
                </svg>
            </div>
            <div>
                <b>ENV MONITOR</b>
                <span>环境监测平台</span>
            </div>
        </div>

        <h1>让每一度温度<br><span class="grad">都被实时看见</span></h1>
        <p class="lead">部署于 openEuler 24.03 LTS 的环境监测系统：5 秒采集一次温湿度，实时曲线、登录鉴权、容器化双入口，服务由 systemd 托管自愈。</p>

        <div class="preview">
            <div class="preview-head">
                <span class="live-dot"></span>
                机房 A 区 · 实时监测
                <b>24.6℃ / 58%</b>
            </div>
            <svg viewBox="0 0 320 108" preserveAspectRatio="none">
                <defs>
                    <linearGradient id="lgArea" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0" stop-color="#22d3ee" stop-opacity=".38"/>
                        <stop offset="1" stop-color="#22d3ee" stop-opacity="0"/>
                    </linearGradient>
                </defs>
                <path d="M0 78 C30 70 42 52 66 58 S104 86 128 70 S168 34 194 44 S232 76 258 58 S294 30 320 38 L320 108 L0 108 Z" fill="url(#lgArea)"/>
                <path class="chart-path" d="M0 78 C30 70 42 52 66 58 S104 86 128 70 S168 34 194 44 S232 76 258 58 S294 30 320 38"/>
                <path class="chart-path2" d="M0 92 C34 88 48 74 74 78 S112 96 136 86 S176 62 202 68 S244 88 268 78 S300 60 320 64"/>
            </svg>
            <div class="preview-foot">
                <span><i style="background:#22d3ee"></i>温度</span>
                <span><i style="background:#a3e635"></i>湿度</span>
                <span>每 5 秒自动刷新</span>
            </div>
        </div>

        <ul class="features">
            <li><i></i>Nginx 反向代理 · 80</li>
            <li><i></i>Flask + MariaDB</li>
            <li><i></i>Docker 容器化 · 8080</li>
            <li><i></i>systemd 崩溃自愈</li>
        </ul>
    </section>

    <section class="panel">
        <div class="card" id="card">
            <h2>欢迎回来</h2>
            <p class="sub">登录后查看实时监测数据</p>

            <div class="tabs">
                <button id="tab-login" class="active" onclick="switchTab('login')">登 录</button>
                <button id="tab-register" onclick="switchTab('register')">注 册</button>
            </div>

            <form id="login-form" onsubmit="return doLogin(event)">
                <label class="field">
                    <input type="text" id="login-username" placeholder=" " required autocomplete="username" autofocus>
                    <span class="fi">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                            <circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-7 8-7s8 3 8 7"/>
                        </svg>
                    </span>
                    <span class="fl">用户名</span>
                </label>
                <label class="field">
                    <input type="password" id="login-password" placeholder=" " required autocomplete="current-password">
                    <span class="fi">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                            <rect x="4" y="10" width="16" height="11" rx="2.5"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>
                        </svg>
                    </span>
                    <span class="fl">密码</span>
                    <button type="button" class="eye" onclick="togglePwd('login-password', this)" tabindex="-1" aria-label="显示密码">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M2 12s3.8-6.5 10-6.5S22 12 22 12s-3.8 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="2.8"/>
                        </svg>
                    </button>
                </label>
                <button type="submit" class="btn" id="login-btn"><span>登 录</span></button>
                <div class="msg" id="login-msg"></div>
            </form>

            <form id="register-form" style="display:none" onsubmit="return doRegister(event)">
                <label class="field">
                    <input type="text" id="reg-username" placeholder=" " required autocomplete="username">
                    <span class="fi">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                            <circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-7 8-7s8 3 8 7"/>
                        </svg>
                    </span>
                    <span class="fl">用户名</span>
                </label>
                <label class="field">
                    <input type="password" id="reg-password" placeholder=" " required autocomplete="new-password">
                    <span class="fi">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                            <rect x="4" y="10" width="16" height="11" rx="2.5"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>
                        </svg>
                    </span>
                    <span class="fl">密码</span>
                </label>
                <button type="submit" class="btn" id="register-btn"><span>注 册</span></button>
                <div class="msg" id="register-msg"></div>
            </form>
        </div>
        <p class="hint">openEuler 24.03 LTS · Flask · MariaDB · Docker</p>
    </section>
</main>

<script>
    function switchTab(tab) {
        document.getElementById('tab-login').className = tab === 'login' ? 'active' : '';
        document.getElementById('tab-register').className = tab === 'register' ? 'active' : '';
        document.getElementById('login-form').style.display = tab === 'login' ? 'block' : 'none';
        document.getElementById('register-form').style.display = tab === 'register' ? 'block' : 'none';
        document.getElementById('login-msg').textContent = '';
        document.getElementById('register-msg').textContent = '';
        if (tab === 'login') document.getElementById('login-username').focus();
        else document.getElementById('reg-username').focus();
    }

    function togglePwd(id, btn) {
        const input = document.getElementById(id);
        input.type = input.type === 'password' ? 'text' : 'password';
        btn.style.color = input.type === 'text' ? '#67e8f9' : '';
    }

    function shakeCard() {
        const card = document.getElementById('card');
        card.classList.remove('shake');
        void card.offsetWidth;
        card.classList.add('shake');
    }

    async function doLogin(e) {
        e.preventDefault();
        const btn = document.getElementById('login-btn');
        const msg = document.getElementById('login-msg');
        const u = document.getElementById('login-username').value.trim();
        const p = document.getElementById('login-password').value;
        btn.disabled = true;
        btn.innerHTML = '<span class="spinner"></span><span>登录中</span>';
        msg.textContent = '';
        try {
            const res = await fetch('/api/login', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({username: u, password: p})
            }).then(r => r.json());
            if (res.code === 0) {
                msg.innerHTML = '<span class="success">登录成功，正在进入…</span>';
                btn.innerHTML = '<span>登录成功</span>';
                setTimeout(() => { window.location.href = '/'; }, 350);
                return false;
            }
            msg.innerHTML = '<span class="error">' + res.msg + '</span>';
            shakeCard();
            btn.disabled = false;
            btn.innerHTML = '<span>登 录</span>';
        } catch (err) {
            msg.innerHTML = '<span class="error">网络异常，请稍后重试</span>';
            shakeCard();
            btn.disabled = false;
            btn.innerHTML = '<span>登 录</span>';
        }
        return false;
    }

    async function doRegister(e) {
        e.preventDefault();
        const btn = document.getElementById('register-btn');
        const msg = document.getElementById('register-msg');
        const u = document.getElementById('reg-username').value.trim();
        const p = document.getElementById('reg-password').value;
        btn.disabled = true;
        btn.innerHTML = '<span class="spinner"></span><span>提交中</span>';
        msg.textContent = '';
        try {
            const res = await fetch('/api/register', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({username: u, password: p})
            }).then(r => r.json());
            if (res.code === 0) {
                msg.innerHTML = '<span class="success">注册成功，请登录</span>';
                setTimeout(() => {
                    switchTab('login');
                    document.getElementById('login-username').value = u;
                    document.getElementById('login-password').focus();
                }, 900);
                btn.innerHTML = '<span>注 册</span>';
            } else {
                msg.innerHTML = '<span class="error">' + res.msg + '</span>';
                shakeCard();
                btn.innerHTML = '<span>注 册</span>';
            }
        } catch (err) {
            msg.innerHTML = '<span class="error">网络异常，请稍后重试</span>';
            shakeCard();
            btn.innerHTML = '<span>注 册</span>';
        }
        btn.disabled = false;
        return false;
    }

    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            document.getElementById('login-password').value = '';
            document.getElementById('reg-password').value = '';
        }
    });
</script>
</body>
</html>
"""

INDEX_PAGE = r"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>环境监测平台 · 实时数据</title>
<style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    :root {
        --cyan: #22d3ee; --cyan-2: #67e8f9;
        --violet: #a78bfa; --pink: #fb7185; --lime: #a3e635; --amber: #fbbf24;
        --txt: #eaf0ff; --muted: #8b96b8; --line: rgba(255,255,255,.10);
    }
    html { scroll-behavior: smooth; }
    body {
        font-family: "Segoe UI", "Microsoft YaHei", "PingFang SC", system-ui, sans-serif;
        background: #060913; color: var(--txt); min-height: 100vh;
        overflow-x: hidden; -webkit-font-smoothing: antialiased;
    }
    /* ---------- 背景 ---------- */
    .bg {
        position: fixed; inset: 0; z-index: -2; overflow: hidden;
        background:
            radial-gradient(1100px 720px at 12% -8%, rgba(34,211,238,.17), transparent 55%),
            radial-gradient(900px 700px at 88% -2%, rgba(167,139,250,.20), transparent 55%),
            radial-gradient(1000px 900px at 50% 116%, rgba(251,113,133,.12), transparent 55%),
            #060913;
    }
    .bg .grid {
        position: absolute; inset: -40%;
        background-image:
            linear-gradient(rgba(255,255,255,.032) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255,255,255,.032) 1px, transparent 1px);
        background-size: 64px 64px;
        -webkit-mask-image: radial-gradient(circle at 50% 30%, #000 0%, transparent 72%);
        mask-image: radial-gradient(circle at 50% 30%, #000 0%, transparent 72%);
        transform: perspective(650px) rotateX(10deg);
    }
    .blob { position: absolute; border-radius: 50%; filter: blur(90px); opacity: .48; animation: float 20s ease-in-out infinite; }
    .b1 { width: 440px; height: 440px; background: #0891b2; left: -9%; top: -12%; }
    .b2 { width: 400px; height: 400px; background: #7c3aed; right: -7%; top: 2%; animation-delay: -7s; }
    .b3 { width: 380px; height: 380px; background: #db2777; left: 42%; bottom: -18%; animation-delay: -13s; opacity: .3; }
    #particles { position: absolute; inset: 0; width: 100%; height: 100%; }
    @keyframes float {
        0%,100% { transform: translate3d(0,0,0) scale(1); }
        50% { transform: translate3d(32px,-30px,0) scale(1.09); }
    }
    /* ---------- 顶栏 ---------- */
    .nav {
        position: sticky; top: 16px; z-index: 30;
        max-width: 1340px; width: calc(100% - 40px); margin: 16px auto 0;
        display: flex; align-items: center; justify-content: space-between; gap: 16px;
        padding: 12px 18px; border-radius: 18px;
        background: rgba(12,18,38,.68); border: 1px solid var(--line);
        backdrop-filter: blur(22px) saturate(150%);
        box-shadow: 0 20px 50px -20px rgba(0,0,0,.85), inset 0 1px 0 rgba(255,255,255,.07);
    }
    .brand { display: flex; align-items: center; gap: 12px; min-width: 0; }
    .logo {
        width: 42px; height: 42px; border-radius: 13px; display: grid; place-items: center;
        background: linear-gradient(135deg, #22d3ee, #a78bfa 60%, #fb7185);
        color: #04121f; box-shadow: 0 10px 26px rgba(34,211,238,.32); flex: none;
    }
    .brand h1 { font-size: 17px; letter-spacing: 1.5px; font-weight: 650; white-space: nowrap; }
    .brand p { font-size: 10px; letter-spacing: 2.4px; color: #6f7da3; margin-top: 3px; white-space: nowrap; }
    .nav-right { display: flex; align-items: center; gap: 14px; }
    .pill {
        display: flex; align-items: center; gap: 7px; padding: 7px 12px; border-radius: 999px;
        font-size: 12px; color: #c9f7e8; letter-spacing: .5px;
        background: rgba(52,211,153,.10); border: 1px solid rgba(52,211,153,.28);
        transition: .3s;
    }
    .pill.off { color: #ffd1d8; background: rgba(251,113,133,.12); border-color: rgba(251,113,133,.35); }
    .dot { width: 7px; height: 7px; border-radius: 50%; background: #34d399; box-shadow: 0 0 0 0 rgba(52,211,153,.6); animation: ping 2s infinite; flex: none; }
    .pill.off .dot { background: #fb7185; box-shadow: 0 0 0 0 rgba(251,113,133,.6); }
    @keyframes ping {
        0% { box-shadow: 0 0 0 0 rgba(52,211,153,.55); }
        70% { box-shadow: 0 0 0 9px rgba(52,211,153,0); }
        100% { box-shadow: 0 0 0 0 rgba(52,211,153,0); }
    }
    .clock {
        font-size: 14px; letter-spacing: 1.6px; color: #cfe6ff; font-variant-numeric: tabular-nums;
        padding: 7px 12px; border-radius: 10px; background: rgba(255,255,255,.04);
        border: 1px solid rgba(255,255,255,.07);
    }
    .user { display: flex; align-items: center; gap: 10px; }
    .avatar {
        width: 34px; height: 34px; border-radius: 50%; display: grid; place-items: center;
        font-size: 13px; font-weight: 600; color: #06202c; flex: none;
        background: linear-gradient(135deg, #67e8f9, #a78bfa);
        box-shadow: 0 0 0 2px rgba(255,255,255,.10);
    }
    .user-txt { line-height: 1.25; }
    .user-txt b { font-size: 13px; font-weight: 600; }
    .user-txt span { display: block; font-size: 10.5px; color: #7f8db3; letter-spacing: .5px; }
    .logout {
        font-size: 12px; color: #9fb0d6; text-decoration: none; padding: 7px 12px;
        border-radius: 9px; border: 1px solid rgba(255,255,255,.10);
        background: rgba(255,255,255,.03); transition: .25s; white-space: nowrap;
    }
    .logout:hover { color: #fff; border-color: rgba(251,113,133,.45); background: rgba(251,113,133,.12); }
    /* ---------- 主体 ---------- */
    main { max-width: 1340px; margin: 0 auto; padding: 24px 20px 44px; }
    .hero { display: flex; align-items: flex-end; justify-content: space-between; gap: 20px; margin: 10px 2px 22px; }
    .hero h2 {
        font-size: 29px; letter-spacing: .6px; line-height: 1.3;
        background: linear-gradient(92deg, #e0f2fe, #a5f3fc 30%, #c4b5fd 65%, #fbcfe8);
        -webkit-background-clip: text; background-clip: text; color: transparent;
    }
    .hero .sub { color: #8290b5; font-size: 13px; margin-top: 8px; letter-spacing: .3px; }
    .hero .sub b { color: #a5f3fc; font-weight: 500; }
    .refresh {
        display: flex; align-items: center; gap: 10px; padding: 9px 14px 9px 10px;
        border-radius: 14px; background: rgba(255,255,255,.045);
        border: 1px solid rgba(255,255,255,.09); flex: none;
    }
    .ring { width: 34px; height: 34px; transform: rotate(-90deg); }
    .ring .bgc { fill: none; stroke: rgba(255,255,255,.10); stroke-width: 3; }
    .ring .arc {
        fill: none; stroke: #22d3ee; stroke-width: 3; stroke-linecap: round;
        stroke-dasharray: 100; stroke-dashoffset: 0; transition: stroke-dashoffset 1s linear;
        filter: drop-shadow(0 0 4px rgba(34,211,238,.7));
    }
    .refresh b { display: block; font-size: 12px; font-weight: 600; letter-spacing: .5px; }
    .refresh span { display: block; font-size: 10.5px; color: #7f8db3; margin-top: 2px; }
    /* ---------- 卡片 ---------- */
    .card {
        position: relative; border-radius: 20px; padding: 18px 20px;
        background: linear-gradient(160deg, rgba(255,255,255,.085), rgba(255,255,255,.022));
        border: 1px solid var(--line);
        backdrop-filter: blur(18px) saturate(140%);
        box-shadow: 0 24px 50px -28px rgba(0,0,0,.9), inset 0 1px 0 rgba(255,255,255,.075);
        transition: transform .35s cubic-bezier(.2,.8,.2,1), border-color .35s, box-shadow .35s;
    }
    .card:hover {
        transform: translateY(-3px); border-color: rgba(255,255,255,.19);
        box-shadow: 0 32px 64px -30px rgba(0,0,0,1), inset 0 1px 0 rgba(255,255,255,.11);
    }
    /* ---------- 指标卡 ---------- */
    .stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 18px; }
    .stat { padding: 16px 18px 12px; overflow: hidden; }
    .stat::after {
        content: ''; position: absolute; width: 130px; height: 130px; right: -48px; top: -52px;
        border-radius: 50%; opacity: .5; filter: blur(30px); pointer-events: none;
        background: var(--accent, #22d3ee);
    }
    .stat-top { display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px; }
    .tile {
        width: 38px; height: 38px; border-radius: 12px; display: grid; place-items: center;
        color: #04121f; flex: none;
        background: linear-gradient(135deg, var(--accent, #22d3ee), rgba(255,255,255,.85));
        box-shadow: 0 8px 20px -6px var(--accent, #22d3ee);
    }
    .tag {
        font-size: 10px; letter-spacing: 1px; color: #93a1c6;
        padding: 4px 8px; border-radius: 999px; background: rgba(255,255,255,.05);
        border: 1px solid rgba(255,255,255,.07);
    }
    .stat-num { display: flex; align-items: baseline; gap: 5px; font-variant-numeric: tabular-nums; }
    .stat-num span {
        font-size: 30px; font-weight: 700; letter-spacing: .3px; line-height: 1.1;
        background: linear-gradient(180deg, #fff, #c8d7f5);
        -webkit-background-clip: text; background-clip: text; color: transparent;
    }
    .stat-num i { font-style: normal; font-size: 12px; color: #8b96b8; }
    .stat-label { font-size: 11.5px; color: #8290b5; letter-spacing: .5px; margin-top: 4px; }
    .spark { width: 100%; height: 34px; display: block; margin-top: 6px; }
    .mini-meta { display: flex; gap: 8px; margin-top: 8px; flex-wrap: wrap; }
    .mini-meta span {
        font-size: 10px; color: #93a1c6; padding: 3px 7px; border-radius: 6px;
        background: rgba(255,255,255,.045); border: 1px solid rgba(255,255,255,.06);
    }
    .fresh-state { display: flex; align-items: center; gap: 6px; margin-top: 8px; font-size: 10.5px; color: #7ee7c7; }
    .fresh-state.warn { color: #fbbf24; }
    /* ---------- 主区域 ---------- */
    .main-grid { display: grid; grid-template-columns: 1.9fr 1fr; gap: 16px; margin-bottom: 16px; }
    .card-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; margin-bottom: 12px; }
    .card-head h3 { font-size: 15px; letter-spacing: .8px; font-weight: 600; }
    .card-head p { font-size: 10.5px; color: #7886ab; margin-top: 4px; letter-spacing: .3px; }
    .card-head p b { color: #67e8f9; font-weight: 600; }
    .legend { display: flex; gap: 6px; flex: none; }
    .lg {
        display: flex; align-items: center; gap: 6px; padding: 6px 10px; cursor: pointer;
        border-radius: 8px; font-size: 11px; color: #b9c6e4; font-family: inherit;
        background: rgba(255,255,255,.04); border: 1px solid rgba(255,255,255,.08);
        transition: .2s; opacity: .45;
    }
    .lg.active { opacity: 1; border-color: rgba(255,255,255,.18); background: rgba(255,255,255,.08); }
    .lg i { width: 10px; height: 3px; border-radius: 2px; background: var(--c); box-shadow: 0 0 8px var(--c); }
    .chart-wrap { position: relative; height: 350px; }
    #chart { width: 100%; height: 100%; display: block; cursor: crosshair; }
    .tip {
        position: absolute; pointer-events: none; opacity: 0; transform: translate(-50%, -115%);
        padding: 9px 12px; border-radius: 10px; font-size: 11.5px; line-height: 1.7;
        background: rgba(9,14,30,.94); border: 1px solid rgba(255,255,255,.14);
        box-shadow: 0 16px 36px -12px rgba(0,0,0,.9); transition: opacity .15s; white-space: nowrap;
        z-index: 5;
    }
    .tip b { color: #a5f3fc; font-weight: 600; }
    .tip .h { color: #bef264; }
    /* ---------- 侧栏 ---------- */
    .side { display: flex; flex-direction: column; gap: 16px; }
    .gauge-row { display: flex; justify-content: space-around; gap: 8px; padding: 4px 0 2px; }
    .gauge-item { position: relative; width: 128px; text-align: center; }
    .gauge-item svg { width: 128px; height: 128px; transform: rotate(-90deg); }
    .g-track { fill: none; stroke: rgba(255,255,255,.075); stroke-width: 9; }
    .g-arc { fill: none; stroke-width: 9; stroke-linecap: round; transition: stroke-dashoffset 1s cubic-bezier(.2,.8,.2,1); }
    .g-val {
        position: absolute; top: 38px; left: 0; width: 100%; text-align: center;
        font-variant-numeric: tabular-nums;
    }
    .g-val b { font-size: 27px; font-weight: 700; letter-spacing: .5px; }
    .g-val span { font-size: 11px; color: #8b96b8; margin-left: 2px; }
    .gauge-item p { font-size: 10.5px; color: #8290b5; margin-top: -6px; letter-spacing: .8px; }
    .comfort {
        margin-top: 12px; text-align: center; font-size: 11.5px; letter-spacing: .8px;
        padding: 8px; border-radius: 10px; color: #7ee7c7;
        background: rgba(52,211,153,.09); border: 1px solid rgba(52,211,153,.22);
        transition: .3s;
    }
    .comfort.warn { color: #fbbf24; background: rgba(251,191,36,.09); border-color: rgba(251,191,36,.25); }
    .comfort.mid { color: #93c5fd; background: rgba(96,165,250,.09); border-color: rgba(96,165,250,.25); }
    .status-list { display: flex; flex-direction: column; gap: 2px; }
    .status-row {
        display: flex; align-items: center; gap: 9px; padding: 9px 6px;
        border-radius: 8px; font-size: 12px; transition: background .2s;
    }
    .status-row:hover { background: rgba(255,255,255,.04); }
    .sdot { width: 7px; height: 7px; border-radius: 50%; flex: none; background: #34d399; box-shadow: 0 0 8px rgba(52,211,153,.8); }
    .sdot.warn { background: #fbbf24; box-shadow: 0 0 8px rgba(251,191,36,.8); }
    .sdot.err { background: #fb7185; box-shadow: 0 0 8px rgba(251,113,133,.8); }
    .sname { color: #c3cee8; }
    .sport { color: #65719a; font-size: 10.5px; }
    .status-row em { margin-left: auto; font-style: normal; font-size: 11px; color: #7ee7c7; }
    .status-row em.warn { color: #fbbf24; }
    .status-row em.err { color: #fb7185; }
    .flow {
        display: flex; align-items: center; justify-content: space-between; gap: 4px;
        margin-top: 10px; padding: 10px 8px; border-radius: 10px;
        background: rgba(255,255,255,.03); border: 1px dashed rgba(255,255,255,.10);
        font-size: 10px; color: #93a1c6;
    }
    .flow i { color: #4b587a; font-style: normal; }
    /* ---------- 表格 ---------- */
    .table-card { padding-bottom: 10px; }
    .table-wrap { max-height: 372px; overflow: auto; border-radius: 12px; }
    .table-wrap::-webkit-scrollbar { width: 8px; height: 8px; }
    .table-wrap::-webkit-scrollbar-thumb { background: rgba(255,255,255,.14); border-radius: 4px; }
    .table-wrap::-webkit-scrollbar-track { background: transparent; }
    table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
    thead th {
        position: sticky; top: 0; z-index: 2; text-align: left; font-weight: 500;
        font-size: 10.5px; letter-spacing: 1px; color: #7f8db3; padding: 10px 14px;
        background: rgba(12,18,38,.92); backdrop-filter: blur(10px);
        border-bottom: 1px solid rgba(255,255,255,.08);
    }
    tbody td { padding: 11px 14px; border-bottom: 1px solid rgba(255,255,255,.045); color: #c9d5ee; }
    tbody tr { transition: background .25s; }
    tbody tr:hover { background: rgba(255,255,255,.045); }
    tbody tr:last-child td { border-bottom: none; }
    tbody tr.fresh { animation: rowIn .9s ease; }
    @keyframes rowIn {
        0% { background: rgba(34,211,238,.18); transform: translateY(-4px); }
        100% { background: transparent; transform: translateY(0); }
    }
    .loc { display: inline-flex; align-items: center; gap: 7px; }
    .loc::before {
        content: ''; width: 5px; height: 5px; border-radius: 50%; background: #22d3ee;
        box-shadow: 0 0 8px rgba(34,211,238,.9);
    }
    .badge {
        display: inline-flex; align-items: baseline; gap: 1px; padding: 4px 9px;
        border-radius: 7px; font-size: 12px; font-weight: 600; font-variant-numeric: tabular-nums;
    }
    .badge i { font-style: normal; font-size: 9.5px; opacity: .75; margin-left: 1px; }
    .badge.ok { color: #7ee7c7; background: rgba(52,211,153,.12); border: 1px solid rgba(52,211,153,.22); }
    .badge.cool { color: #93c5fd; background: rgba(96,165,250,.12); border: 1px solid rgba(96,165,250,.24); }
    .badge.hot { color: #fda4af; background: rgba(251,113,133,.12); border: 1px solid rgba(251,113,133,.24); }
    .badge.dry { color: #fcd34d; background: rgba(251,191,36,.11); border: 1px solid rgba(251,191,36,.24); }
    .badge.wet { color: #c4b5fd; background: rgba(167,139,250,.13); border: 1px solid rgba(167,139,250,.25); }
    .mono { color: #8b96b8; font-size: 11.5px; font-variant-numeric: tabular-nums; }
    /* ---------- 页脚 / 提示 ---------- */
    footer {
        display: flex; align-items: center; justify-content: space-between; gap: 12px;
        margin-top: 22px; padding: 0 4px; font-size: 11px; color: #5f6c8f; letter-spacing: .5px;
    }
    footer span { color: #7180a8; }
    .toast {
        position: fixed; left: 50%; bottom: 26px; transform: translate(-50%, 20px);
        padding: 11px 18px; border-radius: 12px; font-size: 12.5px; color: #ffdbe0;
        background: rgba(58,16,28,.94); border: 1px solid rgba(251,113,133,.4);
        box-shadow: 0 18px 40px -12px rgba(0,0,0,.9); opacity: 0; pointer-events: none;
        transition: .3s; z-index: 60;
    }
    .toast.show { opacity: 1; transform: translate(-50%, 0); }
    /* ---------- 响应式 ---------- */
    @media (max-width: 1200px) {
        .stats { grid-template-columns: repeat(2, 1fr); }
        .main-grid { grid-template-columns: 1fr; }
        .side { flex-direction: row; }
        .side > .card { flex: 1; }
    }
    @media (max-width: 760px) {
        .nav { width: calc(100% - 24px); padding: 10px 12px; top: 10px; }
        .brand p, .user-txt, .clock { display: none; }
        main { padding: 18px 12px 34px; }
        .hero { flex-direction: column; align-items: flex-start; gap: 12px; }
        .hero h2 { font-size: 22px; }
        .stats { grid-template-columns: 1fr 1fr; gap: 10px; }
        .stat { padding: 14px; }
        .stat-num span { font-size: 24px; }
        .side { flex-direction: column; }
        .chart-wrap { height: 280px; }
        footer { flex-direction: column; align-items: flex-start; }
    }
</style>
</head>
<body>
<div class="bg">
    <div class="blob b1"></div>
    <div class="blob b2"></div>
    <div class="blob b3"></div>
    <div class="grid"></div>
    <canvas id="particles"></canvas>
</div>

<header class="nav">
    <div class="brand">
        <div class="logo">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                <path d="M10 13.6V5a2 2 0 1 1 4 0v8.6a4 4 0 1 1-4 0z"/>
                <path d="M12 9v6"/>
            </svg>
        </div>
        <div>
            <h1>环境监测平台</h1>
            <p>ENV MONITOR · REAL-TIME</p>
        </div>
    </div>
    <div class="nav-right">
        <div class="pill" id="live-pill"><span class="dot"></span><span id="live-text">实时在线</span></div>
        <div class="clock" id="clock">--:--:--</div>
        <div class="user">
            <div class="avatar">{{ username[0] }}</div>
            <div class="user-txt"><b>{{ username }}</b><span>已登录</span></div>
            <a class="logout" href="/logout">退出登录</a>
        </div>
    </div>
</header>

<main>
    <section class="hero">
        <div>
            <h2 id="greeting">你好</h2>
            <p class="sub"><span id="today">--</span> · 机房 A 区环境数据每 <b>5 秒</b> 自动采集</p>
        </div>
        <div class="refresh">
            <svg class="ring" viewBox="0 0 36 36">
                <circle class="bgc" cx="18" cy="18" r="15.9155"></circle>
                <circle class="arc" id="ring-arc" cx="18" cy="18" r="15.9155"></circle>
            </svg>
            <div>
                <b>自动刷新</b>
                <span id="refresh-num">5 秒</span>
            </div>
        </div>
    </section>

    <section class="stats">
        <article class="card stat" style="--accent:#a78bfa">
            <div class="stat-top">
                <div class="tile">
                    <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                        <ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v6c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 11v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6"/>
                    </svg>
                </div>
                <span class="tag">MariaDB</span>
            </div>
            <div class="stat-num"><span id="total">--</span><i>条</i></div>
            <div class="stat-label">累计采集记录</div>
            <div class="mini-meta"><span>sensor_data</span><span>utf8mb4</span><span>5s/条</span></div>
        </article>

        <article class="card stat" style="--accent:#22d3ee">
            <div class="stat-top">
                <div class="tile">
                    <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M14 14.76V5a2 2 0 1 0-4 0v9.76a4 4 0 1 0 4 0z"/><path d="M12 9v6"/>
                    </svg>
                </div>
                <span class="tag">平均</span>
            </div>
            <div class="stat-num"><span id="avg-temp">--</span><i>℃</i></div>
            <div class="stat-label">平均温度</div>
            <canvas class="spark" id="spark-temp"></canvas>
        </article>

        <article class="card stat" style="--accent:#a3e635">
            <div class="stat-top">
                <div class="tile">
                    <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M12 2.7s6 6.3 6 9.8a6 6 0 0 1-12 0c0-3.5 6-9.8 6-9.8z"/>
                    </svg>
                </div>
                <span class="tag">平均</span>
            </div>
            <div class="stat-num"><span id="avg-hum">--</span><i>%</i></div>
            <div class="stat-label">平均湿度</div>
            <canvas class="spark" id="spark-hum"></canvas>
        </article>

        <article class="card stat" style="--accent:#fb7185">
            <div class="stat-top">
                <div class="tile">
                    <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M3 12h4l2.5-7 5 14 2.5-7h4"/>
                    </svg>
                </div>
                <span class="tag">实时</span>
            </div>
            <div class="stat-num"><span id="fresh">--</span><i>秒前</i></div>
            <div class="stat-label">最新数据新鲜度</div>
            <div class="fresh-state" id="fresh-state"><span class="dot"></span>采集链路正常</div>
        </article>
    </section>

    <section class="main-grid">
        <article class="card">
            <div class="card-head">
                <div>
                    <h3>温湿度实时趋势</h3>
                    <p>最近 20 条采集记录 · 双 Y 轴 · 悬停查看详情</p>
                </div>
                <div class="legend">
                    <button class="lg active" id="lg-temp" data-k="temp" style="--c:#22d3ee"><i></i>温度 ℃</button>
                    <button class="lg active" id="lg-hum" data-k="hum" style="--c:#a3e635"><i></i>湿度 %</button>
                </div>
            </div>
            <div class="chart-wrap">
                <canvas id="chart"></canvas>
                <div class="tip" id="tip"></div>
            </div>
        </article>

        <aside class="side">
            <article class="card">
                <div class="card-head">
                    <div>
                        <h3>实时仪表</h3>
                        <p>最新一条采集数据</p>
                    </div>
                    <span class="tag" id="gauge-time">--:--:--</span>
                </div>
                <div class="gauge-row">
                    <div class="gauge-item">
                        <svg viewBox="0 0 140 140">
                            <defs>
                                <linearGradient id="gradT" x1="0" y1="0" x2="1" y2="1">
                                    <stop offset="0" stop-color="#22d3ee"/>
                                    <stop offset="1" stop-color="#818cf8"/>
                                </linearGradient>
                            </defs>
                            <circle class="g-track" cx="70" cy="70" r="56"></circle>
                            <circle class="g-arc" id="arc-temp" cx="70" cy="70" r="56" stroke="url(#gradT)" stroke-dasharray="351.86" stroke-dashoffset="351.86"></circle>
                        </svg>
                        <div class="g-val"><b id="g-temp">--</b><span>℃</span></div>
                        <p>当前温度</p>
                    </div>
                    <div class="gauge-item">
                        <svg viewBox="0 0 140 140">
                            <defs>
                                <linearGradient id="gradH" x1="0" y1="0" x2="1" y2="1">
                                    <stop offset="0" stop-color="#a3e635"/>
                                    <stop offset="1" stop-color="#34d399"/>
                                </linearGradient>
                            </defs>
                            <circle class="g-track" cx="70" cy="70" r="56"></circle>
                            <circle class="g-arc" id="arc-hum" cx="70" cy="70" r="56" stroke="url(#gradH)" stroke-dasharray="351.86" stroke-dashoffset="351.86"></circle>
                        </svg>
                        <div class="g-val"><b id="g-hum">--</b><span>%</span></div>
                        <p>当前湿度</p>
                    </div>
                </div>
                <div class="comfort" id="comfort">舒适度评估中…</div>
            </article>

            <article class="card">
                <div class="card-head">
                    <div>
                        <h3>服务链路</h3>
                        <p>本次请求耗时 <b id="latency">--</b> ms</p>
                    </div>
                </div>
                <div class="status-list">
                    <div class="status-row">
                        <span class="sdot" id="sd-nginx"></span>
                        <span class="sname">Nginx 反向代理</span>
                        <span class="sport">:80</span>
                        <em id="st-nginx">正常</em>
                    </div>
                    <div class="status-row">
                        <span class="sdot" id="sd-flask"></span>
                        <span class="sname">Flask 应用</span>
                        <span class="sport">:5000</span>
                        <em id="st-flask">正常</em>
                    </div>
                    <div class="status-row">
                        <span class="sdot" id="sd-db"></span>
                        <span class="sname">MariaDB 数据库</span>
                        <span class="sport">:3306</span>
                        <em id="st-db">正常</em>
                    </div>
                    <div class="status-row">
                        <span class="sdot" id="sd-sensor"></span>
                        <span class="sname">数据采集器</span>
                        <span class="sport">5s/条</span>
                        <em id="st-sensor">采集中</em>
                    </div>
                </div>
                <div class="flow">
                    <span>浏览器</span><i>→</i><span>Nginx</span><i>→</i><span>Flask</span><i>→</i><span>MariaDB</span>
                </div>
            </article>
        </aside>
    </section>

    <section class="card table-card">
        <div class="card-head">
            <div>
                <h3>最近采集记录</h3>
                <p>按时间倒序 · 每 5 秒自动更新</p>
            </div>
            <span class="tag" id="table-count">-- 条</span>
        </div>
        <div class="table-wrap">
            <table>
                <thead>
                    <tr>
                        <th style="width:70px">ID</th>
                        <th>监测位置</th>
                        <th style="width:120px">温度</th>
                        <th style="width:120px">湿度</th>
                        <th style="width:150px">采集时间</th>
                    </tr>
                </thead>
                <tbody id="data-body">
                    <tr><td colspan="5" class="mono">正在加载数据…</td></tr>
                </tbody>
            </table>
        </div>
    </section>

    <footer>
        <span>openEuler 24.03 LTS · Flask · MariaDB · Nginx · Docker</span>
        <span>曾善美 · 113120240348</span>
    </footer>
</main>

<div class="toast" id="toast">数据刷新失败，正在重试…</div>

<script>
    const $ = function (id) { return document.getElementById(id); };
    const REFRESH_MS = 5000;

    var chartRows = [];
    var series = { labels: [], temp: [], hum: [] };
    var animFrom = null, animTo = null, animT = 1, animRAF = 0;
    var hoverIdx = -1;
    var showTemp = true, showHum = true;
    var lastMaxId = null;
    var lastSampleTime = null;
    var refreshLeft = 5;
    var latency = null;

    /* ================= 背景粒子 ================= */
    (function () {
        var c = $('particles');
        if (!c) return;
        var x = c.getContext('2d');
        var w = 0, h = 0, dots = [];
        function init() {
            var dpr = Math.min(window.devicePixelRatio || 1, 2);
            w = c.clientWidth; h = c.clientHeight;
            c.width = w * dpr; c.height = h * dpr;
            x.setTransform(dpr, 0, 0, dpr, 0, 0);
            dots = [];
            for (var i = 0; i < 46; i++) {
                dots.push({
                    x: Math.random() * w, y: Math.random() * h,
                    r: Math.random() * 1.7 + 0.5,
                    vx: (Math.random() - 0.5) * 0.22,
                    vy: (Math.random() - 0.5) * 0.22,
                    a: Math.random() * 0.45 + 0.15
                });
            }
        }
        function loop() {
            x.clearRect(0, 0, w, h);
            for (var i = 0; i < dots.length; i++) {
                var d = dots[i];
                d.x += d.vx; d.y += d.vy;
                if (d.x < 0 || d.x > w) d.vx *= -1;
                if (d.y < 0 || d.y > h) d.vy *= -1;
                x.beginPath();
                x.arc(d.x, d.y, d.r, 0, Math.PI * 2);
                x.fillStyle = 'rgba(148,233,255,' + d.a + ')';
                x.fill();
            }
            requestAnimationFrame(loop);
        }
        window.addEventListener('resize', init);
        init(); loop();
    })();

    /* ================= 时间 / 问候 ================= */
    function pad2(n) { return n < 10 ? '0' + n : '' + n; }

    function tickClock() {
        var d = new Date();
        $('clock').textContent = pad2(d.getHours()) + ':' + pad2(d.getMinutes()) + ':' + pad2(d.getSeconds());
    }

    function initGreeting() {
        var d = new Date();
        var h = d.getHours();
        var g = h < 6 ? '夜深了' : h < 9 ? '早上好' : h < 12 ? '上午好' : h < 14 ? '中午好' : h < 18 ? '下午好' : '晚上好';
        $('greeting').textContent = g + '，{{ username }}';
        var weeks = ['日', '一', '二', '三', '四', '五', '六'];
        $('today').textContent = d.getFullYear() + ' 年 ' + (d.getMonth() + 1) + ' 月 ' + d.getDate() + ' 日 · 星期' + weeks[d.getDay()];
    }

    /* ================= 数字动画 ================= */
    function animateNum(el, to, dec) {
        if (!el) return;
        if (!isFinite(to)) { el.textContent = '--'; return; }
        var from = parseFloat(el.getAttribute('data-v') || '0');
        if (!isFinite(from)) from = 0;
        var t0 = performance.now();
        var dur = 750;
        function step(now) {
            var p = Math.min(1, (now - t0) / dur);
            var e = 1 - Math.pow(1 - p, 3);
            var v = from + (to - from) * e;
            el.textContent = dec ? v.toFixed(dec) : Math.round(v).toLocaleString('zh-CN');
            if (p < 1) requestAnimationFrame(step);
            else el.setAttribute('data-v', to);
        }
        requestAnimationFrame(step);
    }

    /* ================= 迷你趋势线 ================= */
    function spark(id, values, color) {
        var c = $(id);
        if (!c) return;
        var dpr = Math.min(window.devicePixelRatio || 1, 2);
        var w = c.clientWidth || 160, h = c.clientHeight || 34;
        c.width = w * dpr; c.height = h * dpr;
        var x = c.getContext('2d');
        x.setTransform(dpr, 0, 0, dpr, 0, 0);
        x.clearRect(0, 0, w, h);
        if (values.length < 2) return;
        var mn = Math.min.apply(null, values), mx = Math.max.apply(null, values);
        var sp = (mx - mn) || 1;
        var pts = values.map(function (v, i) {
            return {
                x: 3 + (w - 6) * i / (values.length - 1),
                y: h - 5 - (h - 11) * (v - mn) / sp
            };
        });
        function path() {
            x.beginPath();
            for (var i = 0; i < pts.length; i++) {
                var p = pts[i];
                if (i === 0) x.moveTo(p.x, p.y);
                else {
                    var q = pts[i - 1];
                    var mxp = (q.x + p.x) / 2;
                    x.bezierCurveTo(mxp, q.y, mxp, p.y, p.x, p.y);
                }
            }
        }
        path();
        x.lineTo(pts[pts.length - 1].x, h);
        x.lineTo(pts[0].x, h);
        x.closePath();
        var g = x.createLinearGradient(0, 0, 0, h);
        g.addColorStop(0, color + '66');
        g.addColorStop(1, color + '00');
        x.fillStyle = g;
        x.fill();
        path();
        x.strokeStyle = color;
        x.lineWidth = 1.9;
        x.lineJoin = 'round';
        x.lineCap = 'round';
        x.shadowColor = color;
        x.shadowBlur = 7;
        x.stroke();
        x.shadowBlur = 0;
    }

    /* ================= 仪表盘 ================= */
    function setGauge(arcId, valId, val, max) {
        var C = 2 * Math.PI * 56;
        var v = Number(val);
        var pct = Math.max(0, Math.min(1, v / max));
        var arc = $(arcId);
        if (arc) arc.style.strokeDashoffset = (C * (1 - pct)).toFixed(2);
        var el = $(valId);
        if (el) el.textContent = v.toFixed(1);
    }

    /* ================= 大图表 ================= */
    var chart = $('chart');
    var ctx = chart.getContext('2d');
    var layout = { l: 54, r: 54, t: 26, b: 36, n: 0, cw: 0 };

    function resizeChart() {
        if (!chart) return;
        var r = chart.parentElement.getBoundingClientRect();
        var dpr = Math.min(window.devicePixelRatio || 1, 2);
        chart.width = Math.floor(r.width * dpr);
        chart.height = Math.floor(r.height * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        drawChart();
    }

    function padArr(a, n) {
        var b = a.slice();
        while (b.length < n) b.push(b.length ? b[b.length - 1] : 0);
        return b.slice(0, n);
    }

    function setChartData(rows) {
        var labels = rows.map(function (r) { return fmtTime(r.created_at, true); });
        var temp = rows.map(function (r) { return Number(r.temperature); });
        var hum = rows.map(function (r) { return Number(r.humidity); });
        var target = { labels: labels, temp: temp, hum: hum };

        if (!series.labels.length) {
            series = target;
            animT = 1;
            drawChart();
            return;
        }
        animFrom = { temp: padArr(series.temp, temp.length), hum: padArr(series.hum, hum.length) };
        animTo = target;
        animT = 0;
        cancelAnimationFrame(animRAF);
        var t0 = performance.now();
        var dur = 650;
        function step(now) {
            var p = Math.min(1, (now - t0) / dur);
            animT = 1 - Math.pow(1 - p, 3);
            drawChart();
            if (p < 1) {
                animRAF = requestAnimationFrame(step);
            } else {
                series = target;
                animFrom = null; animTo = null; animT = 1;
                drawChart();
            }
        }
        animRAF = requestAnimationFrame(step);
    }

    function drawChart() {
        if (!chart) return;
        var W = chart.clientWidth, H = chart.clientHeight;
        if (!W || !H) return;
        ctx.clearRect(0, 0, W, H);

        var active = (animT < 1 && animTo) ? animTo : series;
        var base = (animT < 1 && animFrom) ? animFrom : series;
        var e = animT;
        var n = active.temp.length;

        if (!n) {
            ctx.fillStyle = 'rgba(139,150,184,.7)';
            ctx.font = '13px "Segoe UI", sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText('正在等待采集数据…', W / 2, H / 2);
            return;
        }

        var temps = active.temp.map(function (v, i) {
            return base.temp[i] == null ? v : base.temp[i] + (v - base.temp[i]) * e;
        });
        var hums = active.hum.map(function (v, i) {
            return base.hum[i] == null ? v : base.hum[i] + (v - base.hum[i]) * e;
        });

        var padL = 54, padR = 54, padT = 26, padB = 36;
        var cw = Math.max(10, W - padL - padR);
        var chh = Math.max(10, H - padT - padB);
        layout = { l: padL, r: padR, t: padT, b: padB, n: n, cw: cw };

        function range(arr) {
            var mn = Math.min.apply(null, arr), mx = Math.max.apply(null, arr);
            if (mx - mn < 1) { mn -= 1; mx += 1; }
            var d = (mx - mn) * 0.18;
            return [mn - d, mx + d];
        }
        var tr = range(temps), hr = range(hums);
        function xAt(i) { return padL + (n === 1 ? cw / 2 : cw * i / (n - 1)); }
        function yT(v) { return padT + chh * (1 - (v - tr[0]) / (tr[1] - tr[0])); }
        function yH(v) { return padT + chh * (1 - (v - hr[0]) / (hr[1] - hr[0])); }

        // 网格
        ctx.strokeStyle = 'rgba(255,255,255,.06)';
        ctx.lineWidth = 1;
        for (var i = 0; i <= 4; i++) {
            var gy = padT + chh * i / 4;
            ctx.beginPath();
            ctx.moveTo(padL, gy);
            ctx.lineTo(padL + cw, gy);
            ctx.stroke();
        }

        // 左右刻度
        ctx.font = '10px "Segoe UI", sans-serif';
        ctx.textAlign = 'right';
        for (var j = 0; j <= 4; j++) {
            var ty = padT + chh * j / 4;
            var tv = tr[1] - (tr[1] - tr[0]) * j / 4;
            ctx.fillStyle = 'rgba(103,232,249,.72)';
            ctx.fillText(tv.toFixed(1), padL - 8, ty + 3);
        }
        ctx.textAlign = 'left';
        for (var k = 0; k <= 4; k++) {
            var hy = padT + chh * k / 4;
            var hv = hr[1] - (hr[1] - hr[0]) * k / 4;
            ctx.fillStyle = 'rgba(190,242,100,.72)';
            ctx.fillText(hv.toFixed(0), padL + cw + 8, hy + 3);
        }

        // 时间轴
        ctx.fillStyle = 'rgba(139,150,184,.7)';
        ctx.textAlign = 'center';
        var step = Math.max(1, Math.ceil(n / 6));
        for (var m = 0; m < n; m += step) {
            ctx.fillText(active.labels[m] || '', xAt(m), H - padB + 19);
        }

        function smooth(pts) {
            ctx.beginPath();
            for (var i = 0; i < pts.length; i++) {
                var p = pts[i];
                if (i === 0) ctx.moveTo(p.x, p.y);
                else {
                    var q = pts[i - 1];
                    var mx = (q.x + p.x) / 2;
                    ctx.bezierCurveTo(mx, q.y, mx, p.y, p.x, p.y);
                }
            }
        }

        // 湿度线
        if (showHum) {
            var hpts = hums.map(function (v, i) { return { x: xAt(i), y: yH(v) }; });
            smooth(hpts);
            ctx.strokeStyle = '#a3e635';
            ctx.lineWidth = 2;
            ctx.lineJoin = 'round';
            ctx.lineCap = 'round';
            ctx.shadowColor = 'rgba(163,230,53,.55)';
            ctx.shadowBlur = 10;
            ctx.stroke();
            ctx.shadowBlur = 0;
            for (var p1 = 0; p1 < hpts.length; p1++) {
                ctx.beginPath();
                ctx.arc(hpts[p1].x, hpts[p1].y, 2.3, 0, Math.PI * 2);
                ctx.fillStyle = '#a3e635';
                ctx.fill();
            }
        }

        // 温度面积 + 线
        if (showTemp) {
            var tpts = temps.map(function (v, i) { return { x: xAt(i), y: yT(v) }; });
            smooth(tpts);
            ctx.lineTo(tpts[tpts.length - 1].x, padT + chh);
            ctx.lineTo(tpts[0].x, padT + chh);
            ctx.closePath();
            var grad = ctx.createLinearGradient(0, padT, 0, padT + chh);
            grad.addColorStop(0, 'rgba(34,211,238,.34)');
            grad.addColorStop(0.6, 'rgba(34,211,238,.10)');
            grad.addColorStop(1, 'rgba(34,211,238,0)');
            ctx.fillStyle = grad;
            ctx.fill();

            smooth(tpts);
            ctx.strokeStyle = '#22d3ee';
            ctx.lineWidth = 2.4;
            ctx.lineJoin = 'round';
            ctx.lineCap = 'round';
            ctx.shadowColor = 'rgba(34,211,238,.65)';
            ctx.shadowBlur = 12;
            ctx.stroke();
            ctx.shadowBlur = 0;

            for (var p2 = 0; p2 < tpts.length; p2++) {
                ctx.beginPath();
                ctx.arc(tpts[p2].x, tpts[p2].y, 2.6, 0, Math.PI * 2);
                ctx.fillStyle = '#22d3ee';
                ctx.fill();
            }
            var last = tpts[tpts.length - 1];
            ctx.beginPath();
            ctx.arc(last.x, last.y, 9, 0, Math.PI * 2);
            ctx.fillStyle = 'rgba(34,211,238,.16)';
            ctx.fill();
            ctx.beginPath();
            ctx.arc(last.x, last.y, 4, 0, Math.PI * 2);
            ctx.fillStyle = '#e0fdff';
            ctx.fill();
        }

        // 悬停指示
        if (hoverIdx >= 0 && hoverIdx < n) {
            var hx = xAt(hoverIdx);
            ctx.setLineDash([3, 4]);
            ctx.strokeStyle = 'rgba(255,255,255,.22)';
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.moveTo(hx, padT);
            ctx.lineTo(hx, padT + chh);
            ctx.stroke();
            ctx.setLineDash([]);
            if (showTemp) {
                ctx.beginPath();
                ctx.arc(hx, yT(temps[hoverIdx]), 4.5, 0, Math.PI * 2);
                ctx.fillStyle = '#fff';
                ctx.fill();
                ctx.strokeStyle = '#22d3ee';
                ctx.lineWidth = 2;
                ctx.stroke();
            }
            if (showHum) {
                ctx.beginPath();
                ctx.arc(hx, yH(hums[hoverIdx]), 4.5, 0, Math.PI * 2);
                ctx.fillStyle = '#fff';
                ctx.fill();
                ctx.strokeStyle = '#a3e635';
                ctx.lineWidth = 2;
                ctx.stroke();
            }
        }
    }

    /* 数据库时间由 Flask 序列化，可能是 "YYYY-MM-DD HH:MM:SS" 或
       "Wed, 21 Oct 2026 18:08:19 GMT"（值实为本地时间）。
       这里统一按字面时间构造，避免被当成 UTC 多加 8 小时。 */
    function toDate(s) {
        if (!s) return null;
        var str = String(s);
        var m = str.match(/^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2}):(\d{2})/);
        if (m) return new Date(+m[1], +m[2] - 1, +m[3], +m[4], +m[5], +m[6]);
        m = str.match(/^[A-Za-z]{3},\s*(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})\s+(\d{2}):(\d{2}):(\d{2})/);
        if (m) {
            var months = { Jan: 0, Feb: 1, Mar: 2, Apr: 3, May: 4, Jun: 5, Jul: 6, Aug: 7, Sep: 8, Oct: 9, Nov: 10, Dec: 11 };
            var mo = months[m[2]];
            if (mo == null) return null;
            return new Date(+m[3], mo, +m[1], +m[4], +m[5], +m[6]);
        }
        var d = new Date(str);
        return isNaN(d.getTime()) ? null : d;
    }

    function fmtTime(s, short) {
        var d = toDate(s);
        if (!d) return '';
        var hh = pad2(d.getHours()), mm = pad2(d.getMinutes()), ss = pad2(d.getSeconds());
        if (short) return hh + ':' + mm + ':' + ss;
        return pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()) + ' ' + hh + ':' + mm + ':' + ss;
    }

    function parseTime(s) {
        var d = toDate(s);
        return d ? d.getTime() : null;
    }

    /* ================= 图表交互 ================= */
    if (chart) {
        chart.addEventListener('mousemove', function (ev) {
            var r = chart.getBoundingClientRect();
            var x = ev.clientX - r.left;
            if (!layout.n) return;
            var idx = Math.round((x - layout.l) / layout.cw * (layout.n - 1));
            idx = Math.max(0, Math.min(layout.n - 1, idx));
            if (idx !== hoverIdx) {
                hoverIdx = idx;
                drawChart();
            }
            var row = chartRows[idx];
            if (row) {
                var px = layout.l + (layout.n === 1 ? layout.cw / 2 : layout.cw * idx / (layout.n - 1));
                var tip = $('tip');
                tip.innerHTML = '<b>' + fmtTime(row.created_at, false) + '</b><br>温度 <span style="color:#67e8f9">'
                    + Number(row.temperature).toFixed(1) + ' ℃</span><br>湿度 <span class="h">'
                    + Number(row.humidity).toFixed(1) + ' %</span>';
                tip.style.left = px + 'px';
                tip.style.top = '46px';
                tip.style.opacity = 1;
            }
        });
        chart.addEventListener('mouseleave', function () {
            hoverIdx = -1;
            $('tip').style.opacity = 0;
            drawChart();
        });
        window.addEventListener('resize', resizeChart);
    }

    $('lg-temp').addEventListener('click', function () {
        showTemp = !showTemp;
        this.classList.toggle('active', showTemp);
        drawChart();
    });
    $('lg-hum').addEventListener('click', function () {
        showHum = !showHum;
        this.classList.toggle('active', showHum);
        drawChart();
    });

    /* ================= 表格 ================= */
    function tempBadge(v) {
        var n = Number(v);
        var cls = n < 18 ? 'cool' : n > 27 ? 'hot' : 'ok';
        return '<span class="badge ' + cls + '">' + n.toFixed(1) + '<i>℃</i></span>';
    }

    function humBadge(v) {
        var n = Number(v);
        var cls = n < 40 ? 'dry' : n > 70 ? 'wet' : 'ok';
        return '<span class="badge ' + cls + '">' + n.toFixed(1) + '<i>%</i></span>';
    }

    function renderTable(rows) {
        var newMax = rows.length ? rows[0].id : null;
        var hasNew = lastMaxId !== null && newMax !== lastMaxId;
        $('table-count').textContent = rows.length + ' 条';
        $('data-body').innerHTML = rows.map(function (d, i) {
            var cls = (hasNew && i === 0) ? ' class="fresh"' : '';
            return '<tr' + cls + '>'
                + '<td class="mono">#' + d.id + '</td>'
                + '<td><span class="loc">' + d.location + '</span></td>'
                + '<td>' + tempBadge(d.temperature) + '</td>'
                + '<td>' + humBadge(d.humidity) + '</td>'
                + '<td class="mono">' + fmtTime(d.created_at, false) + '</td>'
                + '</tr>';
        }).join('');
        lastMaxId = newMax;
    }

    /* ================= 渲染主流程 ================= */
    function setLive(ok) {
        var pill = $('live-pill');
        pill.classList.toggle('off', !ok);
        $('live-text').textContent = ok ? '实时在线' : '连接中断';
    }

    function setStatus(id, ok, textOk, textBad) {
        var dot = $('sd-' + id);
        var em = $('st-' + id);
        dot.className = 'sdot' + (ok ? '' : ' err');
        em.className = ok ? '' : 'err';
        em.textContent = ok ? textOk : textBad;
    }

    function comfortOf(t, h) {
        if (t >= 18 && t <= 26 && h >= 40 && h <= 70) return { txt: '环境舒适 · 温湿度均在适宜区间', cls: '' };
        if (t > 28 || h > 75) return { txt: '偏热偏湿 · 建议加强通风', cls: 'warn' };
        if (t < 16) return { txt: '偏凉 · 建议关注机房温度', cls: 'mid' };
        return { txt: '总体正常 · 轻微偏离舒适区间', cls: 'mid' };
    }

    function render(rows, stats) {
        if (!rows || !rows.length) return;
        chartRows = rows.slice().reverse();

        setChartData(chartRows);

        var temps = chartRows.map(function (r) { return Number(r.temperature); });
        var hums = chartRows.map(function (r) { return Number(r.humidity); });
        var latest = chartRows[chartRows.length - 1];

        animateNum($('total'), Number(stats.total), 0);
        animateNum($('avg-temp'), Number(stats.avg_temp), 1);
        animateNum($('avg-hum'), Number(stats.avg_humidity), 1);

        spark('spark-temp', temps.slice(-14), '#22d3ee');
        spark('spark-hum', hums.slice(-14), '#a3e635');

        setGauge('arc-temp', 'g-temp', latest.temperature, 50);
        setGauge('arc-hum', 'g-hum', latest.humidity, 100);
        $('gauge-time').textContent = fmtTime(latest.created_at, true);

        var cf = comfortOf(Number(latest.temperature), Number(latest.humidity));
        var cbox = $('comfort');
        cbox.textContent = cf.txt;
        cbox.className = 'comfort' + (cf.cls ? ' ' + cf.cls : '');

        renderTable(rows);

        lastSampleTime = parseTime(latest.created_at);
        $('latency').textContent = latency == null ? '--' : latency;

        setStatus('nginx', true, '正常', '异常');
        setStatus('flask', true, '正常', '异常');
        setStatus('db', true, '正常', '异常');
    }

    function showToast(txt) {
        var t = $('toast');
        t.textContent = txt;
        t.classList.add('show');
    }
    function hideToast() {
        $('toast').classList.remove('show');
    }

    async function loadData() {
        var t0 = performance.now();
        try {
            var results = await Promise.all([
                fetch('/api/data', { cache: 'no-store' }).then(function (r) { return r.json(); }),
                fetch('/api/stats', { cache: 'no-store' }).then(function (r) { return r.json(); })
            ]);
            var d = results[0], s = results[1];
            if (d.code === 401 || s.code === 401) {
                window.location.href = '/login';
                return;
            }
            if (d.code !== 0) throw new Error('data error');
            latency = Math.round(performance.now() - t0);
            render(d.data, s.data);
            setLive(true);
            hideToast();
        } catch (err) {
            setLive(false);
            showToast('数据刷新失败，正在重试…');
        }
        refreshLeft = 5;
        updateRing();
    }

    /* ================= 刷新倒计时 ================= */
    function updateRing() {
        var arc = $('ring-arc');
        if (arc) arc.style.strokeDashoffset = (100 * (1 - refreshLeft / 5)).toFixed(2);
        $('refresh-num').textContent = refreshLeft + ' 秒';
    }

    /* ================= 每秒心跳 ================= */
    function heartbeat() {
        tickClock();
        refreshLeft -= 1;
        if (refreshLeft < 0) refreshLeft = 0;
        updateRing();

        var sec = null;
        if (lastSampleTime) sec = Math.max(0, Math.round((Date.now() - lastSampleTime) / 1000));
        $('fresh').textContent = sec == null ? '--' : sec;

        var state = $('fresh-state');
        if (sec != null && sec <= 15) {
            state.className = 'fresh-state';
            state.innerHTML = '<span class="dot"></span>采集链路正常';
            setStatus('sensor', true, '采集中', '延迟');
        } else if (sec != null) {
            state.className = 'fresh-state warn';
            state.innerHTML = '<span class="dot"></span>数据略有延迟';
            setStatus('sensor', false, '采集中', '延迟');
        }
    }

    /* ================= 初始化 ================= */
    initGreeting();
    tickClock();
    updateRing();
    resizeChart();
    setInterval(tickClock, 1000);
    setInterval(heartbeat, 1000);
    setInterval(loadData, REFRESH_MS);
    loadData();
</script>
</body>
</html>
"""

@app.route('/login')
def login_page():
    if is_logged_in():
        return redirect(url_for('index'))
    return render_template_string(LOGIN_PAGE)

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    username = data.get('username', '')
    password = data.get('password', '')
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    if user:
        session.permanent = True
        session['username'] = username
        return jsonify({'code': 0, 'msg': '登录成功'})
    return jsonify({'code': 1, 'msg': '用户名或密码错误'})

@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json()
    username = data.get('username', '')
    password = data.get('password', '')
    if not username or not password:
        return jsonify({'code': 1, 'msg': '用户名和密码不能为空'})
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
        conn.commit()
        return jsonify({'code': 0, 'msg': '注册成功'})
    except pymysql.err.IntegrityError:
        return jsonify({'code': 1, 'msg': '用户名已存在'})
    finally:
        cursor.close()
        conn.close()

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login_page'))

@app.route('/api/data')
def get_data():
    if not is_logged_in():
        return jsonify({'code': 401, 'msg': '未登录'}), 401
    conn = get_db()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("SELECT * FROM sensor_data ORDER BY created_at DESC LIMIT 20")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify({'code': 0, 'data': rows})

@app.route('/api/stats')
def get_stats():
    if not is_logged_in():
        return jsonify({'code': 401, 'msg': '未登录'}), 401
    conn = get_db()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("""
        SELECT COUNT(*) as total,
               ROUND(AVG(temperature), 2) as avg_temp,
               ROUND(AVG(humidity), 2) as avg_humidity
        FROM sensor_data
    """)
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return jsonify({'code': 0, 'data': row})

@app.route('/')
def index():
    if not is_logged_in():
        return redirect(url_for('login_page'))
    return render_template_string(INDEX_PAGE, username=session['username'])

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=(os.environ.get('FLASK_DEBUG') == '1'))
