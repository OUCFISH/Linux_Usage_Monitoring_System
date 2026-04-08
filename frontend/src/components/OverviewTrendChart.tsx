import * as echarts from "echarts";
import { Empty } from "antd";
import { useEffect, useRef } from "react";

type TrendPoint = {
  timestamp: string;
  cpu_percent: number;
  memory_percent: number;
};

export function OverviewTrendChart(props: { points: TrendPoint[] }) {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!containerRef.current || props.points.length === 0) {
      return;
    }

    const chart = echarts.init(containerRef.current);
    chart.setOption({
      backgroundColor: "transparent",
      tooltip: {
        trigger: "axis",
        valueFormatter: (value: number) => `${Number(value).toFixed(1)}%`,
      },
      legend: {
        top: 0,
        textStyle: {
          color: "#4b5563",
        },
      },
      grid: {
        left: 36,
        right: 18,
        top: 42,
        bottom: 28,
      },
      xAxis: {
        type: "category",
        boundaryGap: false,
        data: props.points.map((point) =>
          new Date(point.timestamp).toLocaleTimeString("zh-CN", {
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
          })
        ),
        axisLine: {
          lineStyle: {
            color: "#c7d2e0",
          },
        },
      },
      yAxis: {
        type: "value",
        min: 0,
        max: 100,
        axisLabel: {
          formatter: "{value}%",
        },
        splitLine: {
          lineStyle: {
            color: "#e5edf5",
          },
        },
      },
      series: [
        {
          name: "CPU",
          type: "line",
          smooth: true,
          showSymbol: false,
          lineStyle: {
            width: 3,
            color: "#0f766e",
          },
          areaStyle: {
            color: "rgba(15, 118, 110, 0.12)",
          },
          data: props.points.map((point) => point.cpu_percent),
        },
        {
          name: "内存",
          type: "line",
          smooth: true,
          showSymbol: false,
          lineStyle: {
            width: 3,
            color: "#d97706",
          },
          areaStyle: {
            color: "rgba(217, 119, 6, 0.12)",
          },
          data: props.points.map((point) => point.memory_percent),
        },
      ],
    });

    const handleResize = () => chart.resize();
    window.addEventListener("resize", handleResize);

    return () => {
      window.removeEventListener("resize", handleResize);
      chart.dispose();
    };
  }, [props.points]);

  if (props.points.length === 0) {
    return (
      <div style={{ minHeight: 320, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <Empty description="暂无趋势数据" />
      </div>
    );
  }

  return <div ref={containerRef} style={{ width: "100%", height: 320 }} />;
}

