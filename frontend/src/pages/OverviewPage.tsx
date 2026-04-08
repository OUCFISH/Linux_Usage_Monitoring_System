import { Alert, Card, Col, Row, Skeleton, Table, Tag } from "antd";
import { useEffect, useState } from "react";

import { OverviewTrendChart } from "../components/OverviewTrendChart";
import { PageHeader } from "../components/PageHeader";
import { StatCard } from "../components/StatCard";
import { fetchOverviewHistory, fetchOverviewRealtime } from "../services/overview";
import { formatBytes } from "../utils/format";

type OverviewRealtime = {
  host_id: string;
  hostname: string;
  cpu_count: number;
  cpu_percent: number;
  memory_total: number;
  memory_used: number;
  memory_available: number;
  memory_percent: number;
  swap_total: number;
  swap_used: number;
  swap_percent: number;
  load_1: number;
  load_5: number;
  load_15: number;
  process_count: number;
  active_user_count: number;
  alert_count: number;
  top_users: Array<{
    username: string;
    cpu_percent: number;
    memory_bytes: number;
    process_count: number;
    alert_status: string;
  }>;
};

type OverviewHistoryResponse = {
  range: string;
  points: Array<{
    timestamp: string;
    cpu_percent: number;
    memory_used: number;
    swap_used: number;
    load_1: number;
  }>;
};

export function OverviewPage() {
  const [data, setData] = useState<OverviewRealtime | null>(null);
  const [history, setHistory] = useState<OverviewHistoryResponse["points"]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const [next, nextHistory] = await Promise.all([
          fetchOverviewRealtime(),
          fetchOverviewHistory("1h"),
        ]);
        if (!cancelled) {
          setData(next);
          setHistory(nextHistory.points);
          setError(null);
        }
      } catch {
        if (!cancelled) {
          setError("无法获取总览数据，请确认后端服务已启动。");
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    void load();
    const timer = window.setInterval(load, 5000);
    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, []);

  if (loading && !data) {
    return <Skeleton active paragraph={{ rows: 8 }} />;
  }

  const trendPoints = history.map((point) => ({
    timestamp: point.timestamp,
    cpu_percent: point.cpu_percent,
    memory_percent: data && data.memory_total > 0 ? (point.memory_used / data.memory_total) * 100 : 0,
  }));

  return (
    <div className="page-section">
      <PageHeader title="总览" description="查看整机资源状态、Top 用户和告警摘要。" />
      {error ? <Alert type="error" showIcon message={error} /> : null}
      <div className="stat-grid">
        <StatCard title="CPU 使用率" value={data ? data.cpu_percent.toFixed(1) : 0} suffix="%" />
        <StatCard title="内存使用率" value={data ? data.memory_percent.toFixed(1) : 0} suffix="%" />
        <StatCard title="活跃用户数" value={data?.active_user_count ?? 0} />
        <StatCard title="当前告警数" value={data?.alert_count ?? 0} />
      </div>
      <Row gutter={[16, 16]}>
        <Col span={14}>
          <Card title="CPU / 内存实时趋势" bordered={false} style={{ borderRadius: 16, minHeight: 320 }}>
            <OverviewTrendChart points={trendPoints} />
          </Card>
        </Col>
        <Col span={10}>
          <Card title="当前状态摘要" bordered={false} style={{ borderRadius: 16, minHeight: 320 }}>
            <p>主机：{data?.hostname ?? "-"}</p>
            <p>CPU 核心数：{data?.cpu_count ?? 0}</p>
            <p>
              负载：{data?.load_1.toFixed(2) ?? "0.00"} / {data?.load_5.toFixed(2) ?? "0.00"} /{" "}
              {data?.load_15.toFixed(2) ?? "0.00"}
            </p>
            <p>
              内存：{formatBytes(data?.memory_used ?? 0)} / {formatBytes(data?.memory_total ?? 0)}
            </p>
            <p>
              Swap：{formatBytes(data?.swap_used ?? 0)} / {formatBytes(data?.swap_total ?? 0)}
            </p>
            <p>进程数：{data?.process_count ?? 0}</p>
          </Card>
        </Col>
      </Row>
      <Card title="Top 用户占用" bordered={false} style={{ borderRadius: 16 }}>
        <Table
          pagination={false}
          rowKey="username"
          dataSource={data?.top_users ?? []}
          columns={[
            { title: "用户", dataIndex: "username" },
            {
              title: "CPU",
              dataIndex: "cpu_percent",
              render: (value: number) => `${value.toFixed(1)}%`
            },
            {
              title: "内存",
              dataIndex: "memory_bytes",
              render: (value: number) => formatBytes(value)
            },
            { title: "进程数", dataIndex: "process_count" },
            {
              title: "状态",
              dataIndex: "alert_status",
              render: (value: string) => <Tag color={value === "normal" ? "green" : "red"}>{value}</Tag>
            }
          ]}
        />
      </Card>
    </div>
  );
}
