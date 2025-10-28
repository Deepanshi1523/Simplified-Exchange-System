"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import api from "../../lib/api";
import jwtDecode from "jwt-decode";

export default function Dashboard() {
  const router = useRouter();
  const [side, setSide] = useState("BUY");
  const [price, setPrice] = useState("");
  const [quantity, setQuantity] = useState("");
  const [orders, setOrders] = useState([]);
  const [trades, setTrades] = useState([]);
  const [instruments, setInstruments] = useState([]);
  const [selectedInstrument, setSelectedInstrument] = useState(null);
  const [username, setUsername] = useState("");

  // Decode username from JWT
  useEffect(() => {
    const token = localStorage.getItem("token");
    if (token) {
      try {
        const decoded = jwtDecode(token);
        if (decoded.sub) setUsername(decoded.sub);
      } catch (err) {
        console.error("Invalid token", err);
      }
    }
  }, []);

  // Fetch instruments from backend
  const fetchInstruments = async () => {
    try {
      const res = await api.get("/instruments");
      setInstruments(res.data);
      if (res.data.length > 0 && !selectedInstrument) {
        setSelectedInstrument(res.data[0]); // Default to first instrument
      }
    } catch (err) {
      console.error("Error fetching instruments", err);
    }
  };

  // Fetch orders and trades
  const fetchData = async () => {
    try {
      const [o, t] = await Promise.all([
        api.get("/orders"),
        api.get(`/trades?instrument_id=${selectedInstrument.id}`),
      ]);

      if (selectedInstrument) {
        setOrders(
          o.data.filter((o) => o.instrument_id === selectedInstrument.id)
        );
        setTrades(t.data);
      } else {
        setOrders(o.data);
        setTrades(t.data);
      }
    } catch (err) {
      if (err.response?.status === 401) router.push("/");
    }
  };

  // Place order
  const placeOrder = async () => {
    if (!selectedInstrument) {
      alert("Please select an instrument first!");
      return;
    }

    try {
      await api.post("/orders/", {
        instrument_id: selectedInstrument.id,
        side,
        price: parseFloat(price),
        quantity: parseInt(quantity),
      });
      setPrice("");
      setQuantity("");
      fetchData();
    } catch (err) {
      console.error(err);
      alert("Error placing order (maybe not logged in?)");
    }
  };

  // Logout
  const logout = () => {
    localStorage.removeItem("token");
    router.push("/");
  };

  // Auto-refresh every 3 seconds
  useEffect(() => {
    fetchInstruments();
  }, []);

  useEffect(() => {
    if (selectedInstrument) {
      fetchData();
      const interval = setInterval(fetchData, 3000);
      return () => clearInterval(interval);
    }
  }, [selectedInstrument]);

  return (
    <div className="p-6 bg-gray-50 min-h-screen">
      {/* Header */}
      <div className="flex justify-between items-center mb-6">
        <div>
          <h1 className="text-2xl font-bold">Dashboard</h1>
          {username && (
            <p className="text-gray-600 text-sm">
              👋 Welcome, <b>{username}</b>
            </p>
          )}
        </div>
        <button
          onClick={logout}
          className="bg-red-500 text-white px-3 py-1 rounded"
        >
          Logout
        </button>
      </div>

      {/* Instrument Selector */}
      <div className="mb-6 flex items-center gap-3">
        <label className="font-semibold">Instrument:</label>
        <select
          value={selectedInstrument?.id || ""}
          onChange={(e) => {
            const inst = instruments.find(
              (i) => i.id === parseInt(e.target.value)
            );
            setSelectedInstrument(inst);
          }}
          className="border p-2"
        >
          {instruments.map((inst) => (
            <option key={inst.id} value={inst.id}>
              {inst.symbol}
            </option>
          ))}
        </select>
      </div>

      {/* Order placement */}
      <div className="flex gap-2 mb-6">
        <select
          value={side}
          onChange={(e) => setSide(e.target.value)}
          className="border p-2"
        >
          <option value="BUY">BUY</option>
          <option value="SELL">SELL</option>
        </select>
        <input
          type="number"
          placeholder="Price"
          value={price}
          onChange={(e) => setPrice(e.target.value)}
          className="border p-2"
        />
        <input
          type="number"
          placeholder="Quantity"
          value={quantity}
          onChange={(e) => setQuantity(e.target.value)}
          className="border p-2"
        />
        <button
          onClick={placeOrder}
          className="bg-blue-600 text-white px-4 py-2 rounded"
        >
          Place Order
        </button>
      </div>

      {/* Orders & Trades */}
      <div className="grid grid-cols-2 gap-6">
        {/* Orders */}
        <div>
          <h2 className="text-xl font-semibold mb-2">
            My Orders ({selectedInstrument?.symbol})
          </h2>
          <table className="w-full border text-sm">
            <thead className="bg-gray-200">
              <tr>
                <th>ID</th>
                <th>Side</th>
                <th>Price</th>
                <th>Qty</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {orders.length > 0 ? (
                orders.map((o) => (
                  <tr key={o.id} className="text-center border-t">
                    <td>{o.id}</td>
                    <td
                      className={`font-semibold ${
                        o.side === "BUY" ? "text-green-600" : "text-red-600"
                      }`}
                    >
                      {o.side}
                    </td>
                    <td>{o.price}</td>
                    <td>{o.quantity}</td>
                    <td>{o.status}</td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="5" className="text-center text-gray-400 py-2">
                    No orders for {selectedInstrument?.symbol}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {/* Trades */}
        <div>
          <h2 className="text-xl font-semibold mb-2">
            My Trades ({selectedInstrument?.symbol})
          </h2>
          <table className="w-full border text-sm">
            <thead className="bg-gray-200">
              <tr>
                <th>ID</th>
                <th>Price</th>
                <th>Qty</th>
                <th>Time</th>
              </tr>
            </thead>
            <tbody>
              {trades.length > 0 ? (
                trades.map((t) => (
                  <tr key={t.id} className="text-center border-t">
                    <td>{t.id}</td>
                    <td>{t.price}</td>
                    <td>{t.quantity}</td>
                    <td>{new Date(t.timestamp).toLocaleTimeString()}</td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="4" className="text-center text-gray-400 py-2">
                    No trades for {selectedInstrument?.symbol}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
