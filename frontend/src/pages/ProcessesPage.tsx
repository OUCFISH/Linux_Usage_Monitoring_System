import { Alert, Card, Input, Space, Table, Tag } from "antd";
import { useEffect, useState } from "react";

import { PageHeader } from "../components/PageHeader";
import { fetchProcesses } from "../services/processes";
import { formatBytes, formatDuration, formatPercent } from "../utils/format";

type ProcessListItem = {
  username: string;
  pid: number;
  ppid: number;
  status: string;
  cpu_percent: number;
  memory_bytes: number;
  started_at: string;
  runtime_seconds: number;
  command_name: string;
  command_line: string;
  cgroup_path: string;
};

export function ProcessesPage() {
  const [keyword, setKeyword] = useState("");
  const [username, setUsername] = useState("");
  const [items, setItems] = useState<ProcessListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const response = await fetchProcesses({
          keyword: keyword || undefined,
          username: username || undefined,
          sort_by: "cpu_percent",
        });
        if (!cancelled) {
          setItems(response.items);
          setError(null);
        }
      } catch {
        if (!cancelled) {
          setError("无法获取进程数据，请确认后端服务已启动。");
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
  }, [keyword, username]);

  return (
    <div className="page-section">
      <PageHeader title="进程与命令" description="查看当前所有用户正在运行的进程和命令明细。" />
      {error ? <Alert type="error" showIcon message={error} /> : null}
      <Card bordered={false} style={{ borderRadius: 16 }}>
        <Space style={{ marginBottom: 16 }}>
          <Input
            placeholder="搜索命令关键字"
            style={{ width: 240 }}
            value={keyword}
            onChange={(event) => setKeyword(event.target.value)}
          />
          <Input
            placeholder="按用户名筛选"
            style={{ width: 200 }}
            value={username}
            onChange={(event) => setUsername(event.target.value)}
          />
        </Space>
        <Table
          loading={loading}
          rowKey={(record) => `${record.pid}-${record.started_at}`}
          dataSource={items}
          scroll={{ x: 1400 }}
          columns={[
            { title: "用户", dataIndex: "username", width: 120 },
            { title: "PID", dataIndex: "pid", width: 90 },
            { title: "PPID", dataIndex: "ppid", width: 90 },
            {
              title: "状态",
              dataIndex: "status",
              width: 110,
              render: (value: string) => (
                <Tag color={value === "running" ? "green" : "default"}>{value}</Tag>
              ),
            },
            {
              title: "CPU",
              dataIndex: "cpu_percent",
              width: 110,
              render: (value: number) => formatPercent(value),
            },
            {
              title: "内存",
              dataIndex: "memory_bytes",
              width: 130,
              render: (value: number) => formatBytes(value),
            },
            {
              title: "运行时长",
              dataIndex: "runtime_seconds",
              width: 130,
              render: (value: number) => formatDuration(value),
            },
            { title: "命令名", dataIndex: "command_name", width: 160 },
            { title: "命令行", dataIndex: "command_line", ellipsis: true },
            { title: "cgroup", dataIndex: "cgroup_path", ellipsis: true, width: 220 },
          ]}
        />
      </Card>
    </div>
  );
}
