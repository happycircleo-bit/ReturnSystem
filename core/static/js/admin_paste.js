document.addEventListener('DOMContentLoaded', function() {
    
    // ==========================================
    // 功能 1: 粘贴截图自动上传
    // ==========================================
    const imageInput = document.querySelector('input[type="file"][name="image"]');
    
    if (imageInput) {
        document.addEventListener('paste', function(event) {
            const items = (event.clipboardData || event.originalEvent.clipboardData).items;
            for (let index in items) {
                const item = items[index];
                if (item.kind === 'file' && item.type.includes('image/')) {
                    const blob = item.getAsFile();
                    const file = new File([blob], "pasted_image.png", { type: blob.type });
                    const dataTransfer = new DataTransfer();
                    dataTransfer.items.add(file);
                    imageInput.files = dataTransfer.files;
                    
                    showToast('截图已粘贴！');
                    event.preventDefault();
                    break; 
                }
            }
        });
    }

    // ==========================================
    // 功能 2: 增加“清空”按钮 (样式已优化)
    // ==========================================
    
    function addClearButton(targetInput) {
        if (!targetInput) return;

        // 创建按钮
        const clearBtn = document.createElement('button'); // 改用 button 标签
        clearBtn.type = 'button'; // 防止点击触发提交表单
        clearBtn.innerText = '清空';
        
        // --- 样式优化：模仿原生“选择文件”按钮的风格 ---
        Object.assign(clearBtn.style, {
            marginLeft: '10px',
            padding: '3px 10px',
            fontSize: '13px',
            color: '#333',               // 深灰色字体
            backgroundColor: '#f0f0f0',  // 浅灰色背景
            border: '1px solid #999',    // 灰色边框
            borderRadius: '3px',         // 稍微圆角
            cursor: 'pointer',
            verticalAlign: 'middle',     // 垂直居中对齐
            lineHeight: 'normal'
        });

        // 鼠标悬停变色
        clearBtn.onmouseover = function() { 
            this.style.backgroundColor = '#e0e0e0'; 
            this.style.borderColor = '#666';
        };
        clearBtn.onmouseout = function() { 
            this.style.backgroundColor = '#f0f0f0'; 
            this.style.borderColor = '#999';
        };

        // 点击事件
        clearBtn.onclick = function() {
            targetInput.value = ''; 
            if(targetInput.type === 'file') {
                targetInput.value = null; 
            }
            showToast('已清空');
        };

        // 插入到输入框后面
        targetInput.parentNode.insertBefore(clearBtn, targetInput.nextSibling);
    }

    const urlInput = document.querySelector('input[name="image_url"]');
    addClearButton(imageInput);
    addClearButton(urlInput);

    // --- 提示小工具 ---
    function showToast(msg) {
        let old = document.getElementById('my-toast');
        if(old) old.remove();
        const toast = document.createElement('div');
        toast.id = 'my-toast';
        toast.innerText = msg;
        Object.assign(toast.style, {
            position: 'fixed',
            top: '20px',
            left: '50%',
            transform: 'translateX(-50%)',
            background: 'rgba(50, 50, 50, 0.8)', // 改成深灰色背景
            color: '#fff',
            padding: '8px 16px',
            borderRadius: '4px',
            zIndex: '9999',
            fontSize: '14px',
            boxShadow: '0 2px 5px rgba(0,0,0,0.2)'
        });
        document.body.appendChild(toast);
        setTimeout(() => { toast.remove(); }, 2000);
    }
});