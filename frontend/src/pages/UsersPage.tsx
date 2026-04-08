import { Alert, Card, Input, Space, Table, Tag } from "antd";
import { useEffect, useState } from "react";

import { PageHeader } from "../components/PageHeader";
import { fetchUsers } from "../services/users";
import { formatBytes, formatPercent } from "../utils/format";

type UserListItem = {
  username: string;
  uid: number;
  cpu_percent: number;
  memory_bytes: number;
  process_count: number;
  active_process_count: number;
  active_command_count: number;
  alert_status: string;
};

export function UsersPage() {
  const [search, setSearch] = useState("");
  const [items, setItems] = useState<UserListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const response = await fetchUsers({ search, page: 1, page_size: 50, sort_by: "cpu_percent" });
        if (!cancelled) {
          setItems(response.items);
          setError(null);
        }
      } catch {
        if (!cancelled) {
          setError("无法获取用户列表，请确认后端服务已启动。");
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
  }, [search]);

  return (
    <div className="page-section">
      <PageHeader title="用户资源" description="按用户查看 CPU、内存、进程和配额占用情况。" />
      {error ? <Alert type="error" showIcon message={error} /> : null}
      <Card bordered={false} style={{ borderRadius: 16 }}>
        <Space style={{ marginBottom: 16 }}>
          <Input
            placeholder="搜索用户名"
            style={{ width: 240 }}
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
        </Space>
        <Table
          loading={loading}
          rowKey="username"
          dataSource={items}
          columns={[
            { title: "用户", dataIndex: "username" },
            { title: "UID", dataIndex: "uid" },
            {
              title: "CPU",
              dataIndex: "cpu_percent",
              render: (value: number) => formatPercent(value)
            },
            {
              title: "内存",
              dataIndex: "memory_bytes",
              render: (value: number) => formatBytes(value)
            },
            { title: "进程数", dataIndex: "process_count" },
            { title: "活跃进程数", dataIndex: "active_process_count" },
            { title: "活跃命令数", dataIndex: "active_command_count" },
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
