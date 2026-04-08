import { Layout, Menu, Typography } from "antd";
import type { ReactNode } from "react";
import { Link, useLocation } from "react-router-dom";

const { Header, Content, Sider } = Layout;

const items = [
  { key: "/", label: <Link to="/">总览</Link> },
  { key: "/users", label: <Link to="/users">用户</Link> },
  { key: "/processes", label: <Link to="/processes">进程命令</Link> },
  { key: "/alerts", label: <Link to="/alerts">告警</Link> },
  { key: "/quotas", label: <Link to="/quotas">配额</Link> }
];

export function AppLayout({ children }: { children: ReactNode }) {
  const location = useLocation();
  const selectedKey = items.find((item) =>
    location.pathname === "/" ? item.key === "/" : location.pathname.startsWith(item.key)
  )?.key;

  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Sider width={240} theme="light" style={{ borderRight: "1px solid #dde7f0" }}>
        <div style={{ padding: 24 }}>
          <Typography.Title level={4} style={{ margin: 0 }}>
            资源监管系统
          </Typography.Title>
          <Typography.Text type="secondary">Host / User / Process / Alert</Typography.Text>
        </div>
        <Menu mode="inline" selectedKeys={selectedKey ? [selectedKey] : []} items={items} />
      </Sider>
      <Layout>
        <Header
          style={{
            background: "rgba(255, 255, 255, 0.92)",
            borderBottom: "1px solid #dde7f0",
            display: "flex",
            alignItems: "center",
            padding: "0 24px"
          }}
        >
          <Typography.Text strong>服务器资源监管 Web 控制台</Typography.Text>
        </Header>
        <Content style={{ padding: 24 }}>{children}</Content>
      </Layout>
    </Layout>
  );
}

