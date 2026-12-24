<script setup>
import { computed, nextTick, onMounted, onUnmounted, reactive, ref, watch } from 'vue'
import DataGrid from './DataGrid.vue'
import { api, money } from './api.js'

const pages = {
  overview: { label: '业务概览', icon: '▦', intro: '查看客户、银行卡和理财业务的当前情况。' },
  customers: { label: '客户管理', icon: '◎', intro: '办理开户、修改客户资料及查询客户名下的业务。' },
  cards: { label: '银行卡', icon: '▣', intro: '查看卡片归属和余额，办理开卡与销卡。' },
  products: { label: '理财产品', icon: '▥', intro: '查询在册的理财产品、购买金额与理财年限。' },
  assets: { label: '理财资产', icon: '◫', intro: '按客户查询持有资产，并办理申购和赎回。' },
  transfers: { label: '转账与流水', icon: '⇄', intro: '办理银行卡转账，核对付款、入账与历史流水。' },
}

const pageFromHash = () => {
  const key = location.hash.slice(2)
  return Object.hasOwn(pages, key) ? key : 'overview'
}
const page = ref(pageFromHash())
const go = key => { location.hash = '/' + key }
const onRoute = () => { page.value = pageFromHash() }
onMounted(() => window.addEventListener('hashchange', onRoute))
onUnmounted(() => window.removeEventListener('hashchange', onRoute))

const overview = ref({ stats: {}, clients: [], products: [] })
const customers = ref([])
const cards = ref([])
const products = ref([])
const assets = ref({ rows: [], hasMore: false })
const transfers = ref([])
const loading = ref(false)
const connected = ref(false)
const error = ref('')
const notice = ref('')
const search = ref('')
const assetClient = ref('')
const cursors = ref([null])
const cardFilter = ref('')
let requestId = 0

const customerNames = computed(() => Object.fromEntries(customers.value.map(c => [c.id, c.name])))
const productNames = computed(() => Object.fromEntries(products.value.map(p => [p.id, p.name])))
const contains = (...values) => values.some(value =>
  String(value ?? '').toLowerCase().includes(search.value.trim().toLowerCase()))
const visibleCustomers = computed(() => customers.value.filter(c => contains(c.name, c.id, c.phone, c.email)))
const visibleCards = computed(() => cards.value.filter(c => contains(c.number, c.client_id, c.client_name, c.type)))
const visibleProducts = computed(() => products.value.filter(p => contains(p.id, p.name, p.description)))

const clientColumns = [
  { key: 'id', label: '编号', mono: true }, { key: 'name', label: '客户姓名' },
  { key: 'phone', label: '手机号', mono: true }, { key: 'email', label: '电子邮箱' },
]
const cardColumns = [
  { key: 'number', label: '银行卡号', mono: true }, { key: 'type', label: '卡片类型' },
  { key: 'client_name', label: '所属客户' }, { key: 'balance', label: '余额（元）', numeric: true, format: money },
]
const assetColumns = [
  { key: 'id', label: '资产编号', mono: true },
  { key: 'client_id', label: '客户', format: id => customerNames.value[id] ?? id },
  { key: 'product_id', label: '理财产品', format: id => productNames.value[id] ?? id },
  { key: 'status', label: '状态' }, { key: 'amount', label: '申购金额', numeric: true, format: money },
  { key: 'income', label: '收益', numeric: true, format: money },
  { key: 'purchase_date', label: '申购日期', mono: true },
]
const transferColumns = [
  { key: 'id', label: '流水编号', mono: true }, { key: 'from_card', label: '付款卡', mono: true },
  { key: 'to_card', label: '收款卡', mono: true },
  { key: 'amount', label: '金额（元）', numeric: true, format: money },
  { key: 'transferred_at', label: '时间', mono: true },
]
const stats = [
  ['clients', '客户总数', '位', 'customers'], ['cards', '已发行银行卡', '张', 'cards'],
  ['products', '理财产品', '种', 'products'], ['assets', '持有资产', '笔', 'assets'],
]
const statNumber = value => value == null ? '—' : value.toLocaleString('zh-CN')

function assetUrl() {
  const query = new URLSearchParams()
  if (assetClient.value) query.set('clientId', assetClient.value)
  const afterId = cursors.value.at(-1)
  if (afterId !== null) query.set('afterId', afterId)
  return '/assets?' + query
}

async function refresh() {
  const id = ++requestId
  const current = page.value
  loading.value = true
  error.value = ''
  const jobs = {
    overview: [[overview, '/overview']],
    customers: [[customers, '/clients']],
    cards: [[cards, '/cards'], [customers, '/clients']],
    products: [[products, '/products'], [customers, '/clients']],
    assets: [[assets, assetUrl()], [customers, '/clients'], [products, '/products']],
    transfers: [[cards, '/cards'], [transfers, '/transfers?' + new URLSearchParams(cardFilter.value ? { card: cardFilter.value } : {})]],
  }[current]
  try {
    const results = await Promise.all(jobs.map(([, path]) => api(path)))
    if (id !== requestId) return
    jobs.forEach(([state], index) => { state.value = results[index] })
    connected.value = true
  } catch (e) {
    if (id !== requestId) return
    connected.value = false
    error.value = e.message
  } finally {
    if (id === requestId) loading.value = false
  }
}

watch(page, () => {
  search.value = ''
  notice.value = ''
  refresh()
}, { immediate: true })

function filterAssets() {
  cursors.value = [null]
  refresh()
}

function nextAssetPage() {
  if (!assets.value.hasMore) return
  cursors.value.push(assets.value.rows.at(-1).id)
  refresh()
}

function previousAssetPage() {
  if (cursors.value.length <= 1) return
  cursors.value.pop()
  refresh()
}

const dialog = ref(null)
const modal = ref(null)
const form = ref({})
const modalError = ref('')
const modalBusy = ref(false)
const field = (key, label, attributes = {}) => ({ key, label, ...attributes })
const integer = (key, label) => field(key, label, { type: 'number', min: 1, max: 2147483647 })
const clientOptions = () => customers.value.map(c => ({ value: c.id, label: c.name + '（#' + c.id + '）' }))
const productOptions = () => products.value.map(p => ({ value: p.id, label: p.name + '（#' + p.id + '）' }))

async function openModal(config) {
  modalError.value = ''
  form.value = { ...config.values }
  modal.value = config
  await nextTick()
  if (!dialog.value.open) dialog.value.showModal()
}

function closeModal() {
  if (!modalBusy.value) dialog.value.close()
}

function editAccount(row) {
  const editing = Boolean(row)
  openModal({
    title: editing ? '修改客户资料' : '客户开户',
    action: editing ? '保存修改' : '确认开户',
    values: editing ? { name: row.name, phone: row.phone, email: row.email } : {},
    fields: [
      ...(!editing ? [integer('id', '客户编号')] : []),
      field('name', '姓名', { maxlength: 100 }),
      ...(!editing ? [field('idCard', '身份证号', { maxlength: 20 })] : []),
      field('phone', '手机号', { maxlength: 20 }),
      field('email', '电子邮箱（选填）', { type: 'email', optional: true, maxlength: 30 }),
    ],
    run: values => api(editing ? '/clients/' + row.id : '/clients', editing ? 'PUT' : 'POST',
      { ...values, ...(!editing ? { id: Number(values.id) } : {}) }),
    success: editing ? '客户资料已更新。' : '客户开户成功。',
  })
}

function openCard(clientId = '') {
  openModal({
    title: '办理银行卡', action: '确认开卡', description: '新卡类型为储蓄卡，初始余额为 ¥0.00。',
    values: { clientId }, fields: [
      field('clientId', '所属客户', { options: clientOptions() }),
      field('number', '银行卡号', { maxlength: 30 }),
    ],
    run: values => api('/cards', 'POST', { number: values.number, clientId: Number(values.clientId) }),
    success: '开卡成功。',
  })
}

function purchase(productId = '') {
  openModal({
    title: '申购理财产品', action: '确认申购',
    values: { productId, clientId: assetClient.value },
    fields: [field('clientId', '客户', { options: clientOptions() }),
      field('productId', '理财产品', { options: productOptions() }),
      integer('assetId', '新资产编号'), integer('amount', '申购金额（元）')],
    run: values => api('/assets', 'POST', Object.fromEntries(
      Object.entries(values).map(([key, value]) => [key, Number(value)]))),
    success: '理财申购成功。',
  })
}

function confirmChange(title, description, action, path, success) {
  openModal({ title, description, action, danger: true, run: () => api(path, 'DELETE'), success })
}

function confirmCloseCard(number) {
  const query = new URLSearchParams({ number })
  confirmChange('注销银行卡', '将注销卡号 ' + number + '。余额未清零的银行卡无法注销。',
    '确认销卡', '/cards?' + query, '销卡成功。')
}

async function showClient(row) {
  try {
    const details = await api('/clients/' + row.id)
    await openModal({ title: details.client.name, details })
  } catch (e) {
    error.value = e.message
  }
}

function showClientAssets(id) {
  closeModal()
  assetClient.value = id
  cursors.value = [null]
  if (page.value === 'assets') refresh()
  else go('assets')
}

async function saveModal() {
  if (!modal.value?.run || modalBusy.value) return
  modalBusy.value = true
  modalError.value = ''
  const config = modal.value
  try {
    await config.run(form.value)
    dialog.value.close()
    notice.value = config.success
    if (page.value === 'assets') cursors.value = [null]
    await refresh()
  } catch (e) {
    modalError.value = e.message
  } finally {
    modalBusy.value = false
  }
}

const transferForm = reactive({ fromCard: '', toCard: '', amount: '' })
const receipt = ref(null)
const transferError = ref('')
const transferBusy = ref(false)
const fromCard = computed(() => cards.value.find(card => card.number === transferForm.fromCard))

async function transfer() {
  if (transferBusy.value) return
  transferBusy.value = true
  transferError.value = ''
  receipt.value = null
  try {
    receipt.value = await api('/transfers', 'POST', { ...transferForm })
    transferForm.amount = ''
    cardFilter.value = ''
    await refresh()
  } catch (e) {
    transferError.value = e.message
  } finally {
    transferBusy.value = false
  }
}
</script>

<template>
  <div class="shell">
    <aside class="sidebar">
      <a class="brand" href="#/overview">
        <span class="bank-mark" aria-hidden="true"><i></i><i></i><i></i></span>
        <span><strong>银行业务工作台</strong><small>Lab5 · 金融实验</small></span>
      </a>
      <nav aria-label="业务导航">
        <a v-for="(item, key) in pages" :key="key" :href="'#/' + key" :class="{ active: page === key }"
           :aria-current="page === key ? 'page' : null">
          <span class="nav-icon" aria-hidden="true">{{ item.icon }}</span>{{ item.label }}
        </a>
      </nav>
      <div class="sidebar-bottom"><span class="environment-key"></span> 本地 openGauss</div>
    </aside>

    <main class="main">
      <header class="topbar">
        <span>业务工作台 <span class="divider">/</span> <strong>{{ pages[page].label }}</strong></span>
        <span class="connection"><i :class="{ online: connected }"></i>{{ connected ? '已连接数据库' : '数据库未连接' }}</span>
      </header>

      <div class="content">
        <header class="page-head">
          <div><h1>{{ pages[page].label }}</h1><p>{{ pages[page].intro }}</p></div>
          <div class="head-actions">
            <button type="button" class="secondary" :disabled="loading" @click="refresh">{{ loading ? '读取中…' : '刷新数据' }}</button>
            <button v-if="page === 'overview' || page === 'customers'" type="button" class="primary" @click="editAccount()">
              <span aria-hidden="true">＋</span> 客户开户
            </button>
            <button v-if="page === 'cards'" type="button" class="primary" :disabled="!customers.length" @click="openCard()">办理开卡</button>
            <button v-if="page === 'assets'" type="button" class="primary" :disabled="!customers.length || !products.length" @click="purchase()">申购产品</button>
          </div>
        </header>
        <div v-if="error" class="alert bad" role="alert">{{ error }}</div>
        <div v-if="notice" class="alert good" role="status">{{ notice }}</div>
        <div v-if="loading" class="loading" role="status">正在读取业务数据…</div>

        <template v-if="page === 'overview'">
          <section class="stat-strip" aria-label="业务数据">
            <a v-for="[key, label, unit, destination] in stats" :key="key" :href="'#/' + destination">
              <span class="stat-label">{{ label }}</span>
              <strong>{{ statNumber(overview.stats[key]) }}</strong><span class="stat-unit">{{ unit }}</span>
            </a>
          </section>
          <div class="overview-grid">
            <section class="panel">
              <header class="panel-head"><div><h2>客户名录</h2><p>按客户编号显示前 5 条</p></div><a href="#/customers">全部客户</a></header>
              <DataGrid :columns="clientColumns.slice(0, 3)" :rows="overview.clients" empty="暂无客户，可以先办理开户。">
                <template #actions="{ row }"><button class="text-button" @click="showClient(row)">详情</button></template>
              </DataGrid>
            </section>
            <section class="panel market">
              <header class="panel-head"><div><h2>理财产品</h2><p>产品金额与年限</p></div><a href="#/products">全部产品</a></header>
              <ul v-if="overview.products.length" class="product-list">
                <li v-for="product in overview.products" :key="product.id">
                  <span><strong>{{ product.name }}</strong><small>{{ product.years ?? '—' }} 年</small></span>
                  <strong class="number">¥ {{ money(product.amount) }}</strong>
                </li>
              </ul>
              <div v-else class="empty">暂无理财产品。</div>
            </section>
          </div>
        </template>

        <section v-else-if="page === 'customers'" class="panel">
          <header class="panel-head"><div><h2>全部客户</h2><p>当前显示 {{ visibleCustomers.length }} 位客户</p></div>
            <label class="search"><span>搜索</span><input v-model="search" placeholder="姓名、编号或手机号"></label>
          </header>
          <DataGrid :columns="clientColumns" :rows="visibleCustomers">
            <template #actions="{ row }">
              <button class="text-button" @click="showClient(row)">详情</button>
              <button class="text-button" @click="editAccount(row)">编辑</button>
              <button class="text-button danger" @click="confirmChange('注销客户账户', '注销 ' + row.name + ' 的账户前，需销卡并赎回名下资产。', '确认销户', '/clients/' + row.id, '销户成功。')">销户</button>
            </template>
          </DataGrid>
        </section>

        <section v-else-if="page === 'cards'" class="panel">
          <header class="panel-head"><div><h2>银行卡列表</h2><p>当前显示 {{ visibleCards.length }} 张卡</p></div>
            <label class="search"><span>搜索</span><input v-model="search" placeholder="卡号或客户姓名"></label>
          </header>
          <DataGrid row-key="number" :columns="cardColumns" :rows="visibleCards">
            <template #type="{ row }"><span class="tag">{{ row.type }}</span></template>
            <template #actions="{ row }">
              <button class="text-button danger" @click="confirmCloseCard(row.number)">销卡</button>
            </template>
          </DataGrid>
        </section>

        <section v-else-if="page === 'products'">
          <div class="catalog-toolbar">
            <label class="search"><span>搜索</span><input v-model="search" placeholder="产品名称或编号"></label>
            <span class="subtle">{{ visibleProducts.length }} 种产品</span>
          </div>
          <div v-if="visibleProducts.length" class="catalog">
            <article v-for="product in visibleProducts" :key="product.id" class="panel product-card">
              <div class="product-heading"><h2>{{ product.name }}</h2><span class="tag">#{{ product.id }}</span></div>
              <p>{{ product.description || '暂无产品描述。' }}</p>
              <dl><div><dt>购买金额</dt><dd>¥ {{ money(product.amount) }}</dd></div>
                <div><dt>理财年限</dt><dd>{{ product.years ?? '—' }} 年</dd></div></dl>
              <button class="secondary" :disabled="!customers.length" @click="purchase(product.id)">申购此产品</button>
            </article>
          </div>
          <div v-else class="panel empty">暂无符合条件的理财产品。</div>
        </section>

        <section v-else-if="page === 'assets'" class="panel">
          <header class="panel-head"><div><h2>持有资产</h2><p>按资产编号排序，每页 12 条</p></div>
            <label class="search"><span>客户</span>
              <select v-model="assetClient" aria-label="客户" @change="filterAssets">
                <option value="">全部客户</option>
                <option v-for="client in customers" :key="client.id" :value="client.id">{{ client.name }}（#{{ client.id }}）</option>
              </select>
            </label>
          </header>
          <DataGrid :columns="assetColumns" :rows="assets.rows">
            <template #status="{ row }"><span class="tag" :class="{ frozen: row.status === '冻结' }">{{ row.status || '—' }}</span></template>
            <template #actions="{ row }">
              <button class="text-button danger" @click="confirmChange('赎回理财资产', '确认赎回资产 #' + row.id + '？', '确认赎回', '/assets/' + row.id, '资产已赎回。')">赎回</button>
            </template>
          </DataGrid>
          <footer class="pagination">
            <span>第 {{ cursors.length }} 页</span>
            <button class="secondary" :disabled="loading || cursors.length <= 1" @click="previousAssetPage">上一页</button>
            <button class="secondary" :disabled="loading || !assets.hasMore" @click="nextAssetPage">下一页</button>
          </footer>
        </section>

        <template v-else>
          <div class="transfer-grid">
            <section class="panel">
              <header class="panel-head"><div><h2>银行卡转账</h2><p>请选择付款卡和收款卡。</p></div></header>
              <form class="transfer-form" @submit.prevent="transfer">
                <label>付款卡<select v-model="transferForm.fromCard" aria-label="付款卡" required>
                  <option disabled value="">选择付款卡</option>
                  <option v-for="card in cards" :key="card.number" :value="card.number">
                    {{ card.client_name }} · {{ card.number }}（¥ {{ money(card.balance) }}）
                  </option>
                </select></label>
                <label>收款卡<select v-model="transferForm.toCard" aria-label="收款卡" required>
                  <option disabled value="">选择收款卡</option>
                  <option v-for="card in cards" :key="card.number" :value="card.number" :disabled="card.number === transferForm.fromCard">
                    {{ card.client_name }} · {{ card.number }}
                  </option>
                </select></label>
                <label>转账金额（元）<input v-model="transferForm.amount" inputmode="decimal" required placeholder="0.00"></label>
                <div v-if="transferError" class="alert bad" role="alert">{{ transferError }}</div>
                <button class="primary" :disabled="transferBusy || cards.length < 2">{{ transferBusy ? '转账中…' : '确认转账' }}</button>
              </form>
            </section>
            <section class="panel transfer-note" aria-live="polite">
              <header class="panel-head"><div><h2>{{ receipt ? '转账回执' : '付款卡余额' }}</h2></div></header>
              <div v-if="receipt" class="receipt">
                <span class="tag">转账成功</span>
                <dl><div><dt>流水编号</dt><dd>#{{ receipt.id }}</dd></div>
                  <div><dt>付款卡余额</dt><dd>¥ {{ money(receipt.fromBalance) }}</dd></div>
                  <div><dt>收款卡余额</dt><dd>¥ {{ money(receipt.toBalance) }}</dd></div></dl>
              </div>
              <div v-else class="balance">
                <strong>{{ fromCard ? '¥ ' + money(fromCard.balance) : '—' }}</strong>
                <p>{{ fromCard ? fromCard.client_name + ' · ' + fromCard.number : '选中付款卡后显示余额。' }}</p>
              </div>
            </section>
          </div>
          <section class="panel">
            <header class="panel-head"><div><h2>资金流水</h2><p>最多显示最近 100 笔</p></div>
              <form class="search" @submit.prevent="refresh">
                <input v-model.trim="cardFilter" aria-label="流水卡号" placeholder="按完整卡号查询">
                <button class="secondary">查询</button>
              </form>
            </header>
            <DataGrid :columns="transferColumns" :rows="transfers" empty="暂无符合条件的转账记录。" />
          </section>
        </template>
      </div>
    </main>

    <dialog ref="dialog" aria-labelledby="dialog-title" @cancel="modalBusy && $event.preventDefault()">
      <div v-if="modal" class="dialog-body">
        <header class="dialog-head"><h2 id="dialog-title">{{ modal.title }}</h2>
          <button class="text-button" type="button" aria-label="关闭" :disabled="modalBusy" @click="closeModal">关闭</button>
        </header>
        <template v-if="modal.details">
          <dl class="profile">
            <div><dt>客户编号</dt><dd>#{{ modal.details.client.id }}</dd></div>
            <div><dt>手机号</dt><dd>{{ modal.details.client.phone }}</dd></div>
            <div><dt>身份证号</dt><dd>{{ modal.details.client.id_card }}</dd></div>
            <div><dt>电子邮箱</dt><dd>{{ modal.details.client.email ?? '—' }}</dd></div>
          </dl>
          <h3>名下银行卡</h3>
          <DataGrid row-key="number" :columns="cardColumns.filter(column => column.key !== 'client_name')"
                    :rows="modal.details.cards" empty="该客户暂无银行卡。" />
          <div class="dialog-actions"><button class="secondary" @click="showClientAssets(modal.details.client.id)">查看名下资产</button></div>
        </template>
        <form v-else class="dialog-form" @submit.prevent="saveModal">
          <p v-if="modal.description" class="subtle">{{ modal.description }}</p>
          <label v-for="item in modal.fields" :key="item.key">{{ item.label }}
            <select v-if="item.options" v-model="form[item.key]" :aria-label="item.label" required>
              <option disabled value="">请选择</option>
              <option v-for="option in item.options" :key="option.value" :value="option.value">{{ option.label }}</option>
            </select>
            <input v-else v-model.trim="form[item.key]" :type="item.type || 'text'" :required="!item.optional"
                   :min="item.min" :max="item.max" :maxlength="item.maxlength" />
          </label>
          <div v-if="modalError" class="alert bad" role="alert">{{ modalError }}</div>
          <div class="dialog-actions">
            <button type="button" class="secondary" :disabled="modalBusy" @click="closeModal">取消</button>
            <button :class="modal.danger ? 'destructive' : 'primary'" :disabled="modalBusy">{{ modalBusy ? '处理中…' : modal.action }}</button>
          </div>
        </form>
      </div>
    </dialog>
  </div>
</template>
