import { useState } from "react";
import { QRCodeSVG } from "qrcode.react";
import {
  Alert,
  Button,
  Paper,
  Stack,
  TextField,
  Typography,
} from "@mui/material";

import type { InstrumentLabelRead } from "../model/types";
import { useIssueInstrumentLabelBatch } from "../model/useIssueInstrumentLabelBatch";
import { useRequestInstrumentLabelPrint } from "../model/useRequestInstrumentLabelPrint";

interface InstrumentLabelBatchPrintProps {
  customerId: string;
  customerName: string;
}

function formatPrintDate(date: Date): string {
  return new Intl.DateTimeFormat("ru-RU", { dateStyle: "short" }).format(date);
}

export function InstrumentLabelBatchPrint({
  customerId,
  customerName,
}: InstrumentLabelBatchPrintProps) {
  const [count, setCount] = useState("20");
  const [labels, setLabels] = useState<InstrumentLabelRead[]>([]);
  const [printDate, setPrintDate] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const issueMutation = useIssueInstrumentLabelBatch();
  const printMutation = useRequestInstrumentLabelPrint();
  const isPending = issueMutation.isPending || printMutation.isPending;

  const requestPrint = async (items: InstrumentLabelRead[]) => {
    setPrintDate(formatPrintDate(new Date()));
    await printMutation.mutateAsync({
      customerId,
      labelIds: items.map((label) => label.id),
    });
    window.print();
  };

  const handleIssue = async () => {
    const quantity = Number(count);
    if (!Number.isInteger(quantity) || quantity < 1 || quantity > 500) {
      setErrorMessage("Укажите количество от 1 до 500.");
      return;
    }

    setErrorMessage(null);
    let issuedLabels: InstrumentLabelRead[];
    try {
      issuedLabels = await issueMutation.mutateAsync(quantity);
      setLabels(issuedLabels);
    } catch {
      setErrorMessage("Не удалось выпустить метки.");
      return;
    }

    try {
      await requestPrint(issuedLabels);
    } catch {
      setErrorMessage(
        "Метки выпущены, но запрос на печать не зарегистрирован. Повторите печать.",
      );
    }
  };

  const handleReprint = async () => {
    setErrorMessage(null);
    try {
      await requestPrint(labels);
    } catch {
      setErrorMessage("Не удалось зарегистрировать повторную печать.");
    }
  };

  return (
    <Stack spacing={2}>
      <Stack spacing={0.5}>
        <Typography variant="h6">Метки СИ</Typography>
        <Typography color="text.secondary" variant="body2">
          Выпуск свободных QR-меток для последующей привязки к приборам.
        </Typography>
      </Stack>

      <Paper variant="outlined" sx={{ p: 2 }}>
        <Stack spacing={2} sx={{ maxWidth: 420 }}>
          <TextField
            label="Количество меток"
            type="number"
            size="small"
            value={count}
            onChange={(event) => setCount(event.target.value)}
            slotProps={{ htmlInput: { min: 1, max: 500, step: 1 } }}
            disabled={isPending}
          />
          <Button
            variant="contained"
            onClick={handleIssue}
            disabled={isPending}
          >
            {issueMutation.isPending
              ? "Выпуск..."
              : printMutation.isPending
                ? "Подготовка печати..."
                : "Выпустить и печатать"}
          </Button>

          {labels.length > 0 && (
            <Stack spacing={1}>
              <Typography variant="body2">
                Выпущено меток: {labels.length}. Они остаются свободными до
                привязки к карточкам СИ.
              </Typography>
              <Button
                variant="outlined"
                onClick={handleReprint}
                disabled={isPending}
              >
                Повторить печать этой партии
              </Button>
            </Stack>
          )}

          {errorMessage && <Alert severity="error">{errorMessage}</Alert>}
          {issueMutation.isError && !errorMessage && (
            <Alert severity="error">Не удалось выпустить метки.</Alert>
          )}
        </Stack>
      </Paper>

      {labels.length > 0 && printDate && (
        <div className="instrument-label-print-root" aria-hidden="true">
          {labels.map((label) => (
            <div className="instrument-label-print-sheet" key={label.id}>
              <div className="instrument-label-company">ООО «Сфера»</div>
              <div className="instrument-label-customer">{customerName}</div>
              <QRCodeSVG
                value={label.value}
                size={240}
                level="M"
                includeMargin
                className="instrument-label-qr"
              />
              <div className="instrument-label-code">{label.value}</div>
              <div className="instrument-label-date">{printDate}</div>
            </div>
          ))}
        </div>
      )}

      <style>
        {`
          .instrument-label-print-root {
            display: none;
          }

          @media print {
            @page {
              size: 30mm 40mm;
              margin: 0;
            }

            html,
            body,
            #root {
              width: 30mm !important;
              margin: 0 !important;
              padding: 0 !important;
            }

            body * {
              visibility: hidden !important;
            }

            .instrument-label-print-root,
            .instrument-label-print-root * {
              visibility: visible !important;
            }

            .instrument-label-print-root {
              display: block !important;
              position: absolute;
              top: 0;
              left: 0;
              width: 30mm;
            }

            .instrument-label-print-sheet {
              box-sizing: border-box;
              width: 30mm;
              height: 40mm;
              padding: 1.2mm;
              display: flex;
              flex-direction: column;
              align-items: center;
              justify-content: space-between;
              overflow: hidden;
              break-after: page;
              page-break-after: always;
              color: #000;
              background: #fff;
              font-family: Arial, sans-serif;
              text-align: center;
            }

            .instrument-label-print-sheet:last-child {
              break-after: auto;
              page-break-after: auto;
            }

            .instrument-label-company {
              width: 100%;
              font-size: 6pt;
              font-weight: 700;
              line-height: 1.1;
            }

            .instrument-label-customer {
              width: 100%;
              max-height: 5mm;
              overflow: hidden;
              overflow-wrap: anywhere;
              font-size: 5pt;
              line-height: 1.05;
            }

            .instrument-label-qr {
              display: block;
              width: 21mm;
              height: 21mm;
              flex: 0 0 21mm;
            }

            .instrument-label-code {
              width: 100%;
              font-size: 5pt;
              font-weight: 700;
              letter-spacing: 0.2pt;
              line-height: 1;
              overflow-wrap: anywhere;
            }

            .instrument-label-date {
              font-size: 5pt;
              line-height: 1;
            }
          }
        `}
      </style>
    </Stack>
  );
}
