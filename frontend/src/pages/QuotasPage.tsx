import { Alert, Card, Table, Tag } from "antd";
import { useEffect, useState } from "react";

import { PageHeader } from "../components/PageHeader";
import { fetchQuotas } from "../services/quotas";
import { formatBytes } from "../utils/format";

type QuotaListItem = {
  username: string;
  uid: number;
  cpu_limit_type: string;
  cpu_limit_value: number | null;
  memory_limit_bytes: number | null;
  pids_limit: number | null;
  source_type: string;
  is_enforced: boolean;
};

function formatCpuQuota(item: QuotaListItem): string {
  if (item.cpu_limit_value == null) {
    return "未限制";
  }
  if (item.cpu_limit_type === "percent") {
    return `${item.cpu_limit_value.toFixed(0)}%`;
  }
  return String(item.cpu_limit_value);
}

function formatMemoryQuota(value: number | null): string {
  return value == null ? "未限制" : formatBytes(value);
}

function formatPidsQuota(value: number | null): string {
  return value == null ? "未限制" : String(value);
}

export function QuotasPage() {
  const [items, setItems] = useState<QuotaListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const response = await fetchQuotas();
        if (!cancelled) {
          setItems(response.items);
          setError(null);
        }
      } catch {
        if (!cancelled) {
          setError("无法获取配额数据，请确认后端服务已启动。");
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    void load();
    const timer = window.setInterval(load, 10000);
    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, []);

  return (
    <div className="page-section">
      <PageHeader title="用户配额" description="查看每个用户的资源上限、来源和生效状态。" />
      {error ? <Alert type="error" showIcon message={error} /> : null}
      <Card bordered={false} style={{ borderRadius: 16 }}>
        <Table
          loading={loading}
          rowKey="username"
          dataSource={items}
          columns={[
            { title: "用户", dataIndex: "username" },
            { title: "UID", dataIndex: "uid" },
            {
              title: "CPU",
              render: (_, record: QuotaListItem) => formatCpuQuota(record),
            },
            {
              title: "内存",
              dataIndex: "memory_limit_bytes",
              render: (value: number | null) => formatMemoryQuota(value),
            },
            {
              title: "进程数",
              dataIndex: "pids_limit",
              render: (value: number | null) => formatPidsQuota(value),
            },
            { title: "来源", dataIndex: "source_type" },
            {
              title: "生效",
              dataIndex: "is_enforced",
              render: (value: boolean) => <Tag color={value ? "green" : "default"}>{value ? "是" : "否"}</Tag>,
            },
          ]}
        />
      </Card>
    </div>
  );
}
