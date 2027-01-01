/** Bonus dashboard charts for availability, daily rates, and rental counts. */
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const AVAILABLE = "#1f7a6b";
const RENTED = "#d97706";

export default function Charts({ stats }) {
  if (!stats) {
    return <p className="hint">Loading fleet charts...</p>;
  }

  const availabilityData = [
    { name: "Available", value: stats.available_cars },
    { name: "Rented", value: stats.rented_cars },
  ];

  return (
    <div className="charts">
      <div className="stat-cards">
        <div>
          <strong>{stats.total_cars}</strong>
          <span>Total cars</span>
        </div>
        <div>
          <strong>{stats.available_cars}</strong>
          <span>Free in this window</span>
        </div>
        <div>
          <strong>{stats.rented_cars}</strong>
          <span>Booked in this window</span>
        </div>
        <div>
          <strong>{stats.utilization_percent}%</strong>
          <span>Fleet booked</span>
        </div>
      </div>

      <div className="chart-grid">
        <div className="chart-card">
          <h3>Availability</h3>
          <ResponsiveContainer width="100%" height={220}>
            <PieChart>
              <Pie
                data={availabilityData}
                dataKey="value"
                nameKey="name"
                innerRadius={48}
                outerRadius={74}
                paddingAngle={3}
              >
                <Cell fill={AVAILABLE} />
                <Cell fill={RENTED} />
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-card">
          <h3>Daily rate</h3>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={stats.cars}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis
                dataKey="label"
                hide={stats.cars.length > 6}
                tick={{ fontSize: 11 }}
              />
              <YAxis />
              <Tooltip />
              <Bar
                dataKey="daily_rate"
                name="Daily rate"
                fill={AVAILABLE}
                radius={[6, 6, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-card">
          <h3>Rentals per car</h3>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={stats.cars}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis
                dataKey="label"
                hide={stats.cars.length > 6}
                tick={{ fontSize: 11 }}
              />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar
                dataKey="rental_count"
                name="Rentals"
                fill={RENTED}
                radius={[6, 6, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
