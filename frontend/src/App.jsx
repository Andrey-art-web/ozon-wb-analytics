import { useState, useEffect } from 'react'
import axios from 'axios'

const API = 'http://127.0.0.1:8000'

function App() {
  const [report, setReport] = useState(null)
  const [stock, setStock] = useState(null)
  const [name, setName] = useState('')
  const [productId, setProductId] = useState('')
  const [qty, setQty] = useState('')
  const [cost, setCost] = useState('')
  const [price, setPrice] = useState('')
  const [marketplace, setMarketplace] = useState('ozon')
  const [filterMarketplace, setFilterMarketplace] = useState('')

  const load = async () => {
    const params = filterMarketplace ? { marketplace: filterMarketplace } : {}
    const r = await axios.get(`${API}/report`, { params })
    const s = await axios.get(`${API}/stock`)
    setReport(r.data)
    setStock(s.data)
  }

  useEffect(() => { load() }, [filterMarketplace])

  const addProduct = async () => {
    await axios.post(`${API}/products`, { name })
    setName('')
  }

  const addPurchase = async () => {
    await axios.post(`${API}/purchases`, {
      product_id: +productId,
      quantity: +qty,
      unit_cost: +cost
    })
    load()
  }

  const addSale = async () => {
    await axios.post(`${API}/sales`, {
      product_id: +productId,
      quantity: +qty,
      unit_price: +price,
      marketplace
    })
    load()
  }

  return (
    <div style={{ padding: 20, fontFamily: 'sans-serif' }}>
      <h1>Ozon/WB Analytics</h1>

      <div>
        <label>Фильтр по площадке: </label>
        <select value={filterMarketplace} onChange={e => setFilterMarketplace(e.target.value)}>
          <option value="">Все</option>
          <option value="ozon">Ozon</option>
          <option value="wb">Wildberries</option>
        </select>
      </div>

      {report && (
        <div style={{ margin: '20px 0', padding: 10, background: '#f0f0f0' }}>
          <p>Выручка: {report.revenue} ₽</p>
          <p>Расходы: {report.expenses} ₽</p>
          <p>Прибыль: {report.profit} ₽</p>
          <p>Продаж: {report.sales_count}</p>
        </div>
      )}

      {stock && <pre>Остатки: {JSON.stringify(stock)}</pre>}

      <h3>Добавить товар</h3>
      <input value={name} onChange={e => setName(e.target.value)} placeholder="Название" />
      <button onClick={addProduct}>Создать</button>

      <h3>Поступление</h3>
      <input value={productId} onChange={e => setProductId(e.target.value)} placeholder="ID товара" />
      <input value={qty} onChange={e => setQty(e.target.value)} placeholder="Кол-во" />
      <input value={cost} onChange={e => setCost(e.target.value)} placeholder="Цена закупки" />
      <button onClick={addPurchase}>Добавить</button>

      <h3>Продажа</h3>
      <input value={productId} onChange={e => setProductId(e.target.value)} placeholder="ID товара" />
      <input value={qty} onChange={e => setQty(e.target.value)} placeholder="Кол-во" />
      <input value={price} onChange={e => setPrice(e.target.value)} placeholder="Цена продажи" />
      <select value={marketplace} onChange={e => setMarketplace(e.target.value)}>
        <option value="ozon">Ozon</option>
        <option value="wb">Wildberries</option>
      </select>
      <button onClick={addSale}>Продать</button>
    </div>
  )
}

export default App