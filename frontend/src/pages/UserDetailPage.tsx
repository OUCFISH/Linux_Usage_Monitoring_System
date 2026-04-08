import { Card, Col, Row, Table } from "antd";
import { useParams } from "react-router-dom";

import { PageHeader } from "../components/PageHeader";
import { StatCard } from "../components/StatCard";

export function UserDetailPage() {
  const { username } = useParams();

  return (
    <div className="page-section">
      <PageHeader
        title={`用户详情: ${username || "unknown"}`}
        description="查看用户趋势、当前命令、高资源进程和配额信息。"
      />
      <div className="stat-grid">
        <StatCard title="CPU" value={0} suffix="%" />
        <StatCard title="内存" value={0} suffix="MiB" />
        <StatCard title="进程数" value={0} />
        <StatCard title="告警数" value={0} />
      </div>
      <Row gutter={[16, 16]}>
        <Col span={14}>
          <Card title="趋势图占位" bordered={false} style={{ borderRadius: 16, minHeight: 280 }}>
            后续接入用户 CPU / 内存 / 进程数趋势。
          </Card>
        </Col>
        <Col span={10}>
          <Card title="配额信息" bordered={false} style={{ borderRadius: 16, minHeight: 280 }}>
            <p>CPU：未限制</p>
            <p>内存：未限制</p>
            <p>进程数：未限制</p>
          </Card>
        </Col>
      </Row>
      <Card title="当前运行命令" bordered={false} style={{ borderRadius: 16 }}>
        <Table
          pagination={false}
          dataSource={[{ key: "1", pid: 1, command: "/sbin/init", cpu: "0%", memory: "0 MiB" }]}
          columns={[
            { title: "PID", dataIndex: "pid" },
            { title: "命令", dataIndex: "command" },
            { title: "CPU", dataIndex: "cpu" },
            { title: "内存", dataIndex: "memory" }
          ]}
        />
      </Card>
    </div>
  );
}

