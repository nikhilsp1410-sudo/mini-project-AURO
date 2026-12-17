import React from "react";
import clsx from "clsx";

export function Card({ children, className, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return <div className={clsx("bg-white border rounded-xl shadow-sm", className)} {...props}>{children}</div>;
}

export function CardHeader({ children, className, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return <div className={clsx("border-b pb-4 px-6 pt-6", className)} {...props}>{children}</div>;
}

export function CardTitle({ children, className, ...props }: React.HTMLAttributes<HTMLHeadingElement>) {
  return <h3 className={clsx("text-lg font-bold text-slate-900", className)} {...props}>{children}</h3>;
}

export function CardContent({ children, className, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return <div className={clsx("p-6", className)} {...props}>{children}</div>;
}
