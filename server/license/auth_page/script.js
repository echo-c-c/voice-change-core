// 配置
const API_BASE_URL = 'http://localhost:8000'; // 根据实际情况修改
const REFRESH_INTERVAL = 30000; // 30秒刷新一次

// 全局变量
let machineId = '';
let refreshTimer = null;

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    console.log('Authorization page loaded');
    initializePage();
});

// 初始化页面
async function initializePage() {
    showStatus('正在获取机器信息...', 'info');
    
    try {
        // 获取机器码和已激活的授权
        const response = await fetch(`${API_BASE_URL}/api/v1/license/machine-info`);
        
        if (!response.ok) {
            throw new Error('Failed to fetch machine info');
        }
        
        const data = await response.json();
        
        if (data.success) {
            machineId = data.machine_id;
            document.getElementById('machineId').value = machineId;
            
            // 显示已激活的授权
            displayLicenses(data.licenses);
            
            // 启动定期刷新
            startRefreshTimer();
            
            hideStatus();
        } else {
            throw new Error('Invalid response from server');
        }
    } catch (error) {
        console.error('Error initializing page:', error);
        showStatus('无法连接到授权服务器，请检查服务是否启动', 'error');
    }
}

// 复制机器码
function copyMachineId() {
    const machineIdInput = document.getElementById('machineId');
    machineIdInput.select();
    document.execCommand('copy');
    
    // 显示复制成功提示
    const btn = event.target;
    const originalText = btn.textContent;
    btn.textContent = '✓ 已复制';
    btn.style.background = '#28a745';
    
    setTimeout(() => {
        btn.textContent = originalText;
        btn.style.background = '';
    }, 2000);
}

// 激活授权
async function activateLicense() {
    const licenseKeyInput = document.getElementById('licenseKey');
    const licenseKey = licenseKeyInput.value.trim();
    
    if (!licenseKey) {
        showStatus('请输入授权码', 'error');
        return;
    }
    
    // 禁用按钮，显示加载状态
    const btn = event.target;
    btn.disabled = true;
    btn.innerHTML = '<span class="loading"></span> 正在激活...';
    
    showStatus('正在激活授权...', 'info');
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/v1/license/activate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                license_key: licenseKey,
                machine_id: machineId,
                device_name: getDeviceName()
            })
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            showStatus('✓ 授权激活成功！', 'success');
            licenseKeyInput.value = '';
            
            // 刷新授权列表
            await refreshLicenses();
            
            // 2秒后显示跳转提示
            setTimeout(() => {
                showStatus('授权已激活，3秒后自动跳转回登录界面...', 'success');
            }, 2000);
            
            // 5秒后自动跳转回登录界面
            setTimeout(() => {
                // 尝试关闭当前标签页
                window.close();
                // 如果无法关闭（浏览器安全策略），则跳转到登录页面
                setTimeout(() => {
                    window.location.href = 'http://localhost:18888';
                }, 500);
            }, 5000);
        } else {
            showStatus(`激活失败：${data.detail || data.message || '未知错误'}`, 'error');
        }
    } catch (error) {
        console.error('Error activating license:', error);
        showStatus('激活失败：无法连接到授权服务器', 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '🚀 激活授权';
    }
}

// 刷新授权列表
async function refreshLicenses() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/v1/license/machine-info`);
        
        if (!response.ok) {
            console.error('Failed to refresh licenses');
            return;
        }
        
        const data = await response.json();
        
        if (data.success) {
            displayLicenses(data.licenses);
        }
    } catch (error) {
        console.error('Error refreshing licenses:', error);
    }
}

// 显示授权列表
function displayLicenses(licenses) {
    const section = document.getElementById('licensesSection');
    const listContainer = document.getElementById('licensesList');
    
    if (!licenses || licenses.length === 0) {
        section.style.display = 'none';
        return;
    }
    
    section.style.display = 'block';
    listContainer.innerHTML = '';
    
    licenses.forEach(license => {
        const item = createLicenseItem(license);
        listContainer.appendChild(item);
    });
}

// 创建授权项
function createLicenseItem(license) {
    const div = document.createElement('div');
    div.className = 'license-item';
    
    // 检查是否即将过期或已过期
    let expiryClass = '';
    let expiryInfo = '';
    
    if (license.expires_at) {
        const now = new Date();
        const expiresAt = new Date(license.expires_at);
        const timeLeft = expiresAt - now;
        
        if (timeLeft <= 0) {
            expiryClass = 'expired';
            expiryInfo = '<span class="countdown danger">❌ 已过期</span>';
        } else if (timeLeft <= 24 * 60 * 60 * 1000) {
            expiryClass = 'expiring-soon';
            expiryInfo = `<span class="countdown warning">⚠ ${formatTimeLeft(timeLeft)}</span>`;
        } else {
            expiryInfo = `<span class="countdown">⏰ ${formatTimeLeft(timeLeft)}</span>`;
        }
    } else {
        expiryInfo = '<span class="countdown">♾️ 永久有效</span>';
    }
    
    div.className += ' ' + expiryClass;
    
    const productTypeMap = {
        'standard': '标准版',
        'professional': '专业版',
        'enterprise': '企业版'
    };
    
    div.innerHTML = `
        <div class="license-key">${license.license_key}</div>
        <div class="license-info">
            <span>📦 版本：${productTypeMap[license.product_type] || license.product_type}</span>
            <span>⏱️ 状态：${expiryInfo}</span>
            ${license.expires_at ? `<span>📅 过期时间：${formatDateTime(license.expires_at)}</span>` : ''}
            ${license.bound_at ? `<span>🔗 绑定时间：${formatDateTime(license.bound_at)}</span>` : ''}
        </div>
    `;
    
    return div;
}

// 格式化剩余时间
function formatTimeLeft(milliseconds) {
    const seconds = Math.floor(milliseconds / 1000);
    const minutes = Math.floor(seconds / 60);
    const hours = Math.floor(minutes / 60);
    const days = Math.floor(hours / 24);
    
    if (days > 0) {
        return `${days}天 ${hours % 24}小时`;
    } else if (hours > 0) {
        return `${hours}小时 ${minutes % 60}分钟`;
    } else if (minutes > 0) {
        return `${minutes}分钟`;
    } else {
        return `${seconds}秒`;
    }
}

// 格式化日期时间
function formatDateTime(isoString) {
    const date = new Date(isoString);
    return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// 获取设备名称
function getDeviceName() {
    return navigator.platform || 'Unknown Device';
}

// 显示状态消息
function showStatus(message, type) {
    const statusDiv = document.getElementById('statusMessage');
    statusDiv.textContent = message;
    statusDiv.className = `status-message show ${type}`;
}

// 隐藏状态消息
function hideStatus() {
    const statusDiv = document.getElementById('statusMessage');
    statusDiv.className = 'status-message';
}

// 启动定期刷新定时器
function startRefreshTimer() {
    if (refreshTimer) {
        clearInterval(refreshTimer);
    }
    
    refreshTimer = setInterval(async () => {
        console.log('Refreshing licenses...');
        await refreshLicenses();
    }, REFRESH_INTERVAL);
}

// 停止定期刷新
function stopRefreshTimer() {
    if (refreshTimer) {
        clearInterval(refreshTimer);
        refreshTimer = null;
    }
}

// 页面卸载时清理
window.addEventListener('beforeunload', function() {
    stopRefreshTimer();
});

// 监听授权码输入框的回车键
document.addEventListener('DOMContentLoaded', function() {
    const licenseKeyInput = document.getElementById('licenseKey');
    if (licenseKeyInput) {
        licenseKeyInput.addEventListener('keypress', function(event) {
            if (event.key === 'Enter') {
                activateLicense();
            }
        });
    }
});

