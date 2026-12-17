import * as React from "react";

export interface TableProps {
  children?: React.ReactNode;
  className?: string;
}

export const Table: React.FC<TableProps> = ({ children, className }) => (
  <table className={["w-full caption-top text-sm", className].filter(Boolean).join(" ")}>
    {children}
  </table>
);
Table.displayName = "Table";

export const TableHeader: React.FC<TableProps> = ({ children, className }) => (
  <thead className={["text-slate-600", className].filter(Boolean).join(" ")}>{children}</thead>
);
TableHeader.displayName = "TableHeader";

export const TableBody: React.FC<TableProps> = ({ children, className }) => (
  <tbody className={["divide-y divide-slate-50/50", className].filter(Boolean).join(" ")}>{children}</tbody>
);
TableBody.displayName = "TableBody";

export const TableFooter: React.FC<TableProps> = ({ children, className }) => (
  <tfoot className={["bg-slate-50/50 border-t", className].filter(Boolean).join(" ")}>{children}</tfoot>
);
TableFooter.displayName = "TableFooter";

export const TableRow: React.FC<TableProps> = ({ children, className }) => (
  <tr className={["border-b border-slate-50/50 last:border-0", className].filter(Boolean).join(" ")}>{children}</tr>
);
TableRow.displayName = "TableRow";

export interface TableHeadProps extends TableProps {
  colspan?: number;
  colSpan?: number;
}

export const TableHead: React.FC<TableHeadProps> = ({ children, className, colspan, colSpan }) => (
  <th colSpan={colSpan || colspan} className={["h-11 px-4 text-left align-middle font-medium text-slate-900", className].filter(Boolean).join(" ")}>
    {children}
  </th>
);
TableHead.displayName = "TableHead";

export interface TableCellProps extends TableProps {
  colspan?: number;
  colSpan?: number;
}

export const TableCell: React.FC<TableCellProps> = ({ children, className, colspan, colSpan }) => (
  <td colSpan={colSpan || colspan} className={["p-4 align-middle", className].filter(Boolean).join(" ")}>{children}</td>
);
TableCell.displayName = "TableCell";

export const TableCaption: React.FC<TableProps> = ({ children, className }) => (
  <caption className={["mt-4 text-sm text-slate-500", className].filter(Boolean).join(" ")}>{children}</caption>
);
TableCaption.displayName = "TableCaption";