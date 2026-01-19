document.addEventListener('DOMContentLoaded', function() {
    const $ = django.jQuery;

    // ==========================================
    // 1. 禁止点击即弹出 (配置搜索框)
    // ==========================================
    function initSelect2Config() {
        const targets = ['#id_product', '#id_store'];
        targets.forEach(selector => {
            const $el = $(selector);
            if ($el.hasClass('select2-hidden-accessible')) {
                // 拦截打开事件，禁止空搜索
                $el.on('select2:opening', function (e) {
                    $(this).data('select2').options.options.minimumInputLength = 1;
                });
                
                // 选中事件
                $el.on('select2:select', function (e) {
                    const type = selector === '#id_product' ? 'product' : 'store';
                    fetchItemInfo(type, e.params.data.id);
                });
                
                // 清空事件
                $el.on('select2:unselect', function (e) {
                     const type = selector === '#id_product' ? 'product' : 'store';
                     const container = document.querySelector(type === 'product' ? '.field-product' : '.field-store');
                     const oldBox = container.querySelector('.info-box-inserted');
                     if (oldBox) oldBox.remove();
                });
            }
        });
    }
    setTimeout(initSelect2Config, 800);


    // ==========================================
    // 2. 渲染表格 (去除图片标题)
    // ==========================================
    function renderTable(type, data) {
        let html = '';
        let targetSelector = '';

        const tableClass = 'info-table';
        const labelClass = 'info-label';
        const valClass = 'info-value';

        if (type === 'product') {
            targetSelector = '.field-product';
            
            // 图片内容
            const imgContent = data.img 
                ? `<img src="${data.img}" style="width:100%; height:100%; object-fit:contain;">` 
                : `<div style="color:#ccc; font-size:13px; text-align:center;">无图片</div>`;

            // --- 构造左右布局 HTML ---
            html = `
            <div class="info-box-container">
                <!-- 顶部标题栏 -->
                <div class="info-main-header">📦 产品详情：${data.name}</div>
                
                <div style="display: flex; height: 100%;">
                    <!-- 左侧：文字信息表 -->
                    <div style="flex: 1;">
                        <table class="${tableClass}" style="border-top:none; border-right:none; border-bottom:none; border-left:none;">
                           <tr>
                                <td class="${labelClass}">销售平台</td><td class="${valClass}">${data.platform}</td>
                                <td class="${labelClass}">销售规格</td><td class="${valClass}">${data.spec}</td>
                           </tr>
                           <tr>
                                <td class="${labelClass}">销售价格</td><td class="${valClass}">¥${data.price}</td>
                                <td class="${labelClass}">产品编码</td><td class="${valClass}">${data.product_code}</td>
                           </tr>
                           <tr>
                                <td class="${labelClass}">退货联系人</td><td class="${valClass}">${data.contact}</td>
                                <td class="${labelClass}">退货电话</td><td class="${valClass}">${data.phone}</td>
                           </tr>
                           <tr>
                                <td class="${labelClass}">退货地址</td><td colspan="3" class="${valClass}">${data.address}</td>
                           </tr>
                           <tr>
                                <td class="${labelClass}" style="border-bottom:none;">售后标准</td>
                                <td colspan="3" class="${valClass}" style="color:#c0392b; border-bottom:none;">
                                    ${data.standard || '暂无'}
                                </td>
                           </tr>
                        </table>
                    </div>

                    <!-- 右侧：图片区域 (去掉了标题和红线) -->
                    <div class="info-img-box">
                        <div class="info-img-content">
                            ${imgContent}
                        </div>
                    </div>
                </div>
            </div>`;

        } else if (type === 'store') {
            targetSelector = '.field-store';
            html = `
            <div class="info-box-container">
                <div class="info-main-header" style="background:#607d8b; border-color:#607d8b;">🏢 门店详情：${data.name}</div>
                <table class="${tableClass}" style="border-top:none; border-bottom:none; border-left:none; border-right:none;">
                   <tr>
                        <td class="${labelClass}">销售平台</td><td class="${valClass}">${data.platform}</td>
                        <td class="${labelClass}">门店编码</td><td class="${valClass}">${data.store_code}</td>
                        <td class="${labelClass}">分公司</td><td class="${valClass}">${data.branch || '--'}</td>
                   </tr>
                   <tr>
                        <td class="${labelClass}">店长ID</td><td class="${valClass}">${data.manager_id}</td>
                        <td class="${labelClass}">店长姓名</td><td class="${valClass}">${data.manager_name}</td>
                        <td class="${labelClass}">店长手机</td><td class="${valClass}">--</td> 
                   </tr>
                   <tr>
                        <td class="${labelClass}" style="border-bottom:none;">提货地址</td>
                        <td colspan="5" class="${valClass}" style="border-bottom:none;">${data.pickup_address}</td>
                   </tr>
                </table>
            </div>`;
        }

        const container = document.querySelector(targetSelector);
        const oldBox = container.querySelector('.info-box-inserted');
        if (oldBox) oldBox.remove();
        
        const div = document.createElement('div');
        div.className = 'info-box-inserted';
        div.innerHTML = html;
        container.appendChild(div);
    }

    function fetchItemInfo(type, id) {
        if(!id) return;
        fetch(`/api/get-info/?type=${type}&id=${id}`).then(r=>r.json()).then(d=>{if(d.success) renderTable(type, d)});
    }

    // ==========================================
    // 3. 其他逻辑 (保持不变)
    // ==========================================
    const refundTypeField = document.querySelector('#id_refund_type');
    const rowsToToggle = ['.field-tracking_no', '.field-shipping_fee', '.field-screenshot', '.field-screenshot_url', '.field-description'];
    const onlyRefundReasonRow = '.field-refund_only_reason';
    const normalReasonRow = '.field-reason';
    function toggleFields() {
        if (!refundTypeField) return;
        if (refundTypeField.value === '仅退款') {
            rowsToToggle.forEach(cls => $(cls).hide());
            $(onlyRefundReasonRow).show(); $(normalReasonRow).hide();
        } else {
            rowsToToggle.forEach(cls => $(cls).show());
            $(onlyRefundReasonRow).hide(); $(normalReasonRow).show();
        }
    }
    if (refundTypeField) {
        refundTypeField.addEventListener('change', toggleFields);
        toggleFields();
    }
    const urlInput = document.querySelector('input[name="screenshot_url"]');
    const fileInput = document.querySelector('input[name="screenshot"]');
    function addClearButton(targetInput) {
        if (!targetInput) return;
        const btn = document.createElement('button');
        btn.type = 'button'; btn.innerText = '清空';
        Object.assign(btn.style, { marginLeft: '10px', padding: '4px 10px', fontSize: '12px', backgroundColor: '#f8f8f8', border: '1px solid #ccc', borderRadius: '3px', cursor: 'pointer', color: '#333' });
        btn.onclick = () => { targetInput.value = ''; if(targetInput.type==='file') targetInput.value = null; };
        targetInput.parentNode.insertBefore(btn, targetInput.nextSibling);
    }
    if (urlInput) {
        addClearButton(urlInput);
        if(fileInput) addClearButton(fileInput);
        document.addEventListener('paste', function(event) {
            const items = (event.clipboardData || event.originalEvent.clipboardData).items;
            for (let index in items) {
                const item = items[index];
                if (item.kind === 'file' && item.type.includes('image/')) {
                    if (fileInput) {
                        const file = new File([item.getAsFile()], "pasted_screenshot.png", { type: item.type });
                        const dt = new DataTransfer(); dt.items.add(file); fileInput.files = dt.files;
                        const t=document.createElement('div');t.innerText='截图已粘贴';Object.assign(t.style,{position:'fixed',top:'20px',left:'50%',transform:'translateX(-50%)',background:'rgba(0,0,0,0.7)',color:'#fff',padding:'8px',borderRadius:'4px',zIndex:'9999'});document.body.appendChild(t);setTimeout(()=>t.remove(),2000);
                        event.preventDefault();
                    } break; 
                }
            }
        });
    }
});