import { useState } from "react";

import {
  Button,
  Checkbox,
  FormControlLabel,
  Link,
  Stack,
  TextField,
  Typography,
} from "@mui/material";

import type { InstrumentTypeRead } from "../model/types";
import type { UpdateInstrumentTypeInput } from "../api/updateInstrumentType";

interface EditInstrumentTypeFormProps {
  instrumentType: InstrumentTypeRead;
  isPending?: boolean;
  onSubmit: (data: UpdateInstrumentTypeInput) => void;
}

function optionalText(value: string): string | null {
  const trimmed = value.trim();
  return trimmed ? trimmed : null;
}

export function EditInstrumentTypeForm({
  instrumentType,
  isPending = false,
  onSubmit,
}: EditInstrumentTypeFormProps) {
  const [name, setName] = useState(instrumentType.name);
  const [manufacturer, setManufacturer] = useState(instrumentType.manufacturer ?? "");
  const [model, setModel] = useState(instrumentType.model ?? "");
  const [measurementType, setMeasurementType] = useState(instrumentType.measurementType ?? "");
  const [accuracyClass, setAccuracyClass] = useState(instrumentType.accuracyClass ?? "");
  const [verificationInterval, setVerificationInterval] = useState(
    instrumentType.verificationIntervalMonths?.toString() ?? "",
  );
  const [description, setDescription] = useState(instrumentType.description ?? "");
  const [batteryReplacementAllowed, setBatteryReplacementAllowed] = useState(
    instrumentType.batteryReplacementAllowed,
  );
  const [isComposite, setIsComposite] = useState(instrumentType.isComposite);
  const [descriptionTypeNumber, setDescriptionTypeNumber] = useState(
    instrumentType.descriptionTypeNumber ?? "",
  );
  const [descriptionTypeVersion, setDescriptionTypeVersion] = useState(
    instrumentType.descriptionTypeVersion ?? "",
  );
  const [descriptionTypeDate, setDescriptionTypeDate] = useState(
    instrumentType.descriptionTypeDate ?? "",
  );
  const [descriptionTypeUrl, setDescriptionTypeUrl] = useState(
    instrumentType.descriptionTypeUrl ?? "",
  );

  const handleSubmit = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const trimmedName = name.trim();
    if (!trimmedName) return;

    onSubmit({
      name: trimmedName,
      manufacturer: optionalText(manufacturer),
      model: optionalText(model),
      measurementType: optionalText(measurementType),
      accuracyClass: optionalText(accuracyClass),
      verificationIntervalMonths: verificationInterval.trim()
        ? Number(verificationInterval)
        : null,
      description: optionalText(description),
      batteryReplacementAllowed,
      isComposite,
      descriptionTypeNumber: optionalText(descriptionTypeNumber),
      descriptionTypeVersion: optionalText(descriptionTypeVersion),
      descriptionTypeDate: descriptionTypeDate || null,
      descriptionTypeUrl: optionalText(descriptionTypeUrl),
    });
  };

  return (
    <Stack component="form" spacing={2} onSubmit={handleSubmit}>
      <Typography variant="h6">Редактирование типа СИ</Typography>
      <TextField label="Наименование типа СИ" required value={name} onChange={(e) => setName(e.target.value)} disabled={isPending} />
      <TextField label="Производитель" value={manufacturer} onChange={(e) => setManufacturer(e.target.value)} disabled={isPending} />
      <TextField label="Модель / модификация" value={model} onChange={(e) => setModel(e.target.value)} disabled={isPending} />
      <TextField label="Тип измерения" value={measurementType} onChange={(e) => setMeasurementType(e.target.value)} disabled={isPending} />
      <TextField label="Класс точности" value={accuracyClass} onChange={(e) => setAccuracyClass(e.target.value)} disabled={isPending} />
      <TextField
        label="Межповерочный интервал, месяцев"
        type="number"
        value={verificationInterval}
        onChange={(e) => setVerificationInterval(e.target.value)}
        slotProps={{ htmlInput: { min: 1, step: 1 } }}
        disabled={isPending}
      />
      <TextField label="Описание" multiline minRows={3} value={description} onChange={(e) => setDescription(e.target.value)} disabled={isPending} />

      <FormControlLabel
        control={
          <Checkbox
            checked={batteryReplacementAllowed}
            onChange={(e) => setBatteryReplacementAllowed(e.target.checked)}
            disabled={isPending}
          />
        }
        label="Допускается замена элемента питания"
      />
      <FormControlLabel
        control={
          <Checkbox
            checked={isComposite}
            onChange={(e) => setIsComposite(e.target.checked)}
            disabled={isPending}
          />
        }
        label="Составное (комплектное) СИ"
      />

      <Typography variant="subtitle1">Описание типа (Росстандарт)</Typography>
      <TextField label="Номер Описания типа" value={descriptionTypeNumber} onChange={(e) => setDescriptionTypeNumber(e.target.value)} disabled={isPending} />
      <TextField label="Версия / редакция" value={descriptionTypeVersion} onChange={(e) => setDescriptionTypeVersion(e.target.value)} disabled={isPending} />
      <TextField
        label="Дата документа"
        type="date"
        value={descriptionTypeDate}
        onChange={(e) => setDescriptionTypeDate(e.target.value)}
        slotProps={{ inputLabel: { shrink: true } }}
        disabled={isPending}
      />
      <TextField
        label="Ссылка на Описание типа в Росстандарте"
        type="url"
        value={descriptionTypeUrl}
        onChange={(e) => setDescriptionTypeUrl(e.target.value)}
        disabled={isPending}
      />
      {descriptionTypeUrl.trim() && (
        <Link
          href={descriptionTypeUrl}
          target="_blank"
          rel="noopener noreferrer"
        >
          Открыть Описание типа
        </Link>
      )}

      <Button type="submit" variant="contained" disabled={!name.trim() || isPending}>
        {isPending ? "Сохранение…" : "Сохранить изменения"}
      </Button>
    </Stack>
  );
}
