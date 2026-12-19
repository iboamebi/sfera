import { Fragment, useState } from "react";

import {
  Alert,
  Button,
  Checkbox,
  Chip,
  FormControlLabel,
  Link,
  MenuItem,
  Paper,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TextField,
  Typography,
} from "@mui/material";
import { useNavigate } from "react-router";

import { useAssignOrderItemInstrument } from "../add-order-item/model/useAssignOrderItemInstrument";
import { useBindInstrumentLabel } from "../../instrument-label/model/useBindInstrumentLabel";
import { useLookupInstrumentLabel } from "../../instrument-label/model/useLookupInstrumentLabel";
import type { InstrumentLabelRead } from "../../instrument-label/model/types";
import { useCreateDevice } from "../../devices/model/useCreateDevice";
import { CreateDeviceForm } from "../../devices/ui/CreateDeviceForm";
import { useDeleteOrderItem } from "../add-order-item/model/useDeleteOrderItem";
import { useUpdateOrderItem } from "../add-order-item/model/useUpdateOrderItem";
import { useOrderItemComponentCandidates } from "../composite-components/model/useOrderItemComponentCandidates";
import { useUpdateOrderItemComponents } from "../composite-components/model/useUpdateOrderItemComponents";
import { DeviceSelector } from "../add-order-item/ui/DeviceSelector";
import type {
  OrderItem,
  OrderItemOperation,
  OrderItemVerification,
} from "../model/types";
import { useCreateVerification } from "../../verifications/create-verification/model/useCreateVerification";
import { useInstrumentTypes } from "../../instrument-type/model/useInstrumentTypes";
import type { VerificationType } from "../../verifications/model/types";

interface OrderItemsProps {
  items: OrderItem[];
  orderId: string;
  customerId: string;
  editable?: boolean;
  allowInstrumentAssignment?: boolean;
}

const OPERATION_LABELS: Record<OrderItemOperation, string> = {
  verification: "Поверка",
  diagnostic: "Диагностика",
  repair: "Ремонт",
  sale: "Продажа",
  battery_replacement: "Замена элемента питания",
};

const OPERATION_OPTIONS = Object.entries(OPERATION_LABELS) as Array<
  [OrderItemOperation, string]
>;

function getTodayDate(): string {
  const today = new Date();
  const year = today.getFullYear();
  const month = String(today.getMonth() + 1).padStart(2, "0");
  const day = String(today.getDate()).padStart(2, "0");

  return `${year}-${month}-${day}`;
}

function formatVerificationDate(value: string): string {
  return new Intl.DateTimeFormat("ru-RU", { dateStyle: "medium" }).format(
    new Date(`${value}T00:00:00`),
  );
}

const VERIFICATION_TYPE_LABELS: Record<VerificationType, string> = {
  PRIMARY: "Первичная",
  PERIODIC: "Периодическая",
  AFTER_REPAIR: "После ремонта",
};

const VERIFICATION_STATUS_LABELS: Record<OrderItemVerification["status"], string> = {
  CREATED: "Создана",
  IN_PROGRESS: "В работе",
  DECIDED: "Решение принято",
  CANCELLED: "Отменена",
};

function getVerificationResultLabel(
  verification: OrderItemVerification,
): string | null {
  if (verification.status !== "DECIDED") {
    return null;
  }

  if (verification.result === "SUITABLE") {
    return "Пригодно";
  }
  if (verification.result === "UNSUITABLE") {
    return "Непригодно";
  }
  return "Результат не указан";
}

function getVerificationColor(
  verification: OrderItemVerification,
): "default" | "warning" | "success" | "error" {
  if (verification.archived) {
    return "default";
  }
  if (verification.status === "CREATED") {
    return "default";
  }
  if (verification.status === "IN_PROGRESS") {
    return "warning";
  }
  if (verification.result === "SUITABLE") {
    return "success";
  }
  if (verification.result === "UNSUITABLE") {
    return "error";
  }
  return "default";
}

export function OrderItems({
  items,
  orderId,
  customerId,
  editable = false,
  allowInstrumentAssignment = false,
}: OrderItemsProps) {
  const navigate = useNavigate();
  const updateMutation = useUpdateOrderItem(orderId);
  const assignInstrumentMutation = useAssignOrderItemInstrument(orderId);
  const lookupLabelMutation = useLookupInstrumentLabel();
  const bindLabelMutation = useBindInstrumentLabel();
  const createDeviceMutation = useCreateDevice();
  const deleteMutation = useDeleteOrderItem(orderId);
  const createVerificationMutation = useCreateVerification(orderId);
  const { data: instrumentTypes = [] } = useInstrumentTypes();
  const [editingItemId, setEditingItemId] = useState<string | null>(null);
  const [editedOperations, setEditedOperations] = useState<OrderItemOperation[]>([]);
  const [assigningItemId, setAssigningItemId] = useState<string | null>(null);
  const [creatingDeviceItemId, setCreatingDeviceItemId] = useState<string | null>(null);
  const [newDeviceSerialNumber, setNewDeviceSerialNumber] = useState("");
  const [selectedInstrumentId, setSelectedInstrumentId] = useState("");
  const [labelValue, setLabelValue] = useState("");
  const [scannedLabel, setScannedLabel] = useState<InstrumentLabelRead | null>(null);
  const [continueWithoutLabel, setContinueWithoutLabel] = useState(false);
  const [labelScanError, setLabelScanError] = useState<string | null>(null);
  const [creatingVerificationItemId, setCreatingVerificationItemId] = useState<string | null>(null);
  const [verificationDate, setVerificationDate] = useState(getTodayDate);
  const [verificationType, setVerificationType] = useState<VerificationType>("PRIMARY");
  const [methodology, setMethodology] = useState("");
  const [componentItemId, setComponentItemId] = useState<string | null>(null);
  const [selectedComponentIds, setSelectedComponentIds] = useState<string[]>([]);
  const componentCandidatesQuery = useOrderItemComponentCandidates(
    orderId,
    componentItemId ?? "",
  );
  const updateComponentsMutation = useUpdateOrderItemComponents(orderId);

  const verificationNumbers = new Map(
    items
      .flatMap((item) => item.verifications)
      .filter((verification) => verification.status !== "CANCELLED")
      .sort(
        (left, right) =>
          left.createdAt.localeCompare(right.createdAt) ||
          left.id.localeCompare(right.id),
      )
      .map((verification, index): [string, number] => [
        verification.id,
        index + 1,
      ]),
  );

  const startEditing = (item: OrderItem) => {
    setEditingItemId(item.id);
    setEditedOperations(item.requestedOperations);
  };

  const toggleOperation = (operation: OrderItemOperation) => {
    setEditedOperations((current) =>
      current.includes(operation)
        ? current.filter((value) => value !== operation)
        : [...current, operation],
    );
  };

  const saveEdit = (itemId: string) => {
    updateMutation.mutate(
      { itemId, requestedOperations: editedOperations },
      { onSuccess: () => setEditingItemId(null) },
    );
  };

  const removeItem = (itemId: string) => {
    if (!window.confirm("Удалить позицию заказа?")) {
      return;
    }
    deleteMutation.mutate(itemId);
  };

  const resetLabelScan = () => {
    setLabelValue("");
    setScannedLabel(null);
    setContinueWithoutLabel(false);
    setLabelScanError(null);
    lookupLabelMutation.reset();
    bindLabelMutation.reset();
  };

  const startAssigningInstrument = (item: OrderItem) => {
    setAssigningItemId(item.id);
    setSelectedInstrumentId("");
    resetLabelScan();
    assignInstrumentMutation.reset();
  };

  const cancelAssigningInstrument = () => {
    setAssigningItemId(null);
    setSelectedInstrumentId("");
    resetLabelScan();
  };

  const lookupScannedLabel = () => {
    const value = labelValue.trim();
    if (!value) return;

    setScannedLabel(null);
    setLabelScanError(null);
    lookupLabelMutation.mutate(value, {
      onSuccess: (label) => {
        if (label.status === "AVAILABLE" && label.instrumentId === null) {
          setScannedLabel(label);
          setContinueWithoutLabel(false);
          return;
        }

        if (label.status === "BOUND" && label.instrumentId) {
          const instrumentAlreadyInOrder = items.some(
            (item) =>
              item.id !== assigningItemId &&
              item.instrumentId === label.instrumentId,
          );
          if (instrumentAlreadyInOrder) {
            setLabelScanError(
              "Это СИ уже назначено другой позиции данного заказа.",
            );
            return;
          }

          setScannedLabel(label);
          setSelectedInstrumentId(label.instrumentId);
          setContinueWithoutLabel(false);
          return;
        }

        setLabelScanError(
          `Метка недоступна для использования: ${label.status}.`,
        );
      },
    });
  };

  const completeInstrumentAssignment = async (
    itemId: string,
    instrumentId: string,
  ) => {
    if (!scannedLabel && !continueWithoutLabel) return;

    setLabelScanError(null);

    try {
      if (scannedLabel) {
        let label = scannedLabel;

        if (label.status === "AVAILABLE") {
          label = await bindLabelMutation.mutateAsync({
            labelId: label.id,
            instrumentId,
          });
          setScannedLabel(label);
        }

        if (
          label.status !== "BOUND" ||
          label.instrumentId !== instrumentId
        ) {
          setLabelScanError(
            "Метка уже связана с другой карточкой СИ. Проверьте выбранный прибор.",
          );
          return;
        }
      }

      await assignInstrumentMutation.mutateAsync({ itemId, instrumentId });
      setAssigningItemId(null);
      setSelectedInstrumentId("");
      resetLabelScan();
    } catch {
      // Mutation errors are displayed in the expanded order-item row.
    }
  };

  const saveInstrumentAssignment = (itemId: string) => {
    if (!selectedInstrumentId) return;
    void completeInstrumentAssignment(itemId, selectedInstrumentId);
  };

  const createDeviceForItem = (data: {
    instrumentTypeId: string;
    name: string;
    serialNumber: string;
  }) => {
    const itemId = creatingDeviceItemId;
    if (!itemId) return;

    createDeviceMutation.mutate(
      { ...data, customerId },
      {
        onSuccess: (device) => {
          setCreatingDeviceItemId(null);
          setSelectedInstrumentId(device.id);
          void completeInstrumentAssignment(itemId, device.id);
        },
      },
    );
  };

  const closeExpandedRow = () => {
    setEditingItemId(null);
    setAssigningItemId(null);
    setCreatingDeviceItemId(null);
    setCreatingVerificationItemId(null);
    setComponentItemId(null);
    setSelectedComponentIds([]);
    setSelectedInstrumentId("");
    resetLabelScan();
  };

  return (
    <Stack spacing={2} sx={{ width: "100%", minWidth: 0 }}>
      <Typography variant="h6">Позиции заказа</Typography>

      {items.length === 0 ? (
        <Typography color="text.secondary" variant="body2">
          Позиции отсутствуют
        </Typography>
      ) : (
        <TableContainer component={Paper} variant="outlined" sx={{ width: "100%" }}>
          <Table size="small" sx={{ minWidth: 1050 }}>
            <TableHead>
              <TableRow>
                <TableCell width={52}>№</TableCell>
                <TableCell>Наименование СИ</TableCell>
                <TableCell>Модель</TableCell>
                <TableCell>Заводской номер</TableCell>
                <TableCell>Тип СИ</TableCell>
                <TableCell>Операции</TableCell>
                <TableCell align="right" width={250}>Действия</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {items.map((item, index) => {
                const hasActiveVerification = item.verifications.some(
                  (verification) =>
                    !verification.archived &&
                    (verification.status === "CREATED" || verification.status === "IN_PROGRESS"),
                );
                const latestCompletedVerification = item.verifications
                  .filter((verification) => verification.status === "DECIDED")
                  .sort(
                    (left, right) =>
                      right.createdAt.localeCompare(left.createdAt) ||
                      right.id.localeCompare(left.id),
                  )[0];
                const displayedVerifications = item.verifications
                  .filter(
                    (verification) =>
                      verification.status !== "CANCELLED" &&
                      (verification.status !== "DECIDED" ||
                        verification.id === latestCompletedVerification?.id),
                  )
                  .sort(
                    (left, right) =>
                      left.createdAt.localeCompare(right.createdAt) ||
                      left.id.localeCompare(right.id),
                  );
                const expanded =
                  editingItemId === item.id ||
                  assigningItemId === item.id ||
                  creatingDeviceItemId === item.id ||
                  creatingVerificationItemId === item.id ||
                  componentItemId === item.id;

                return (
                  <Fragment key={item.id}>
                    <TableRow hover>
                      <TableCell>{index + 1}</TableCell>
                      <TableCell sx={{ minWidth: 190 }}>
                        {item.instrumentId ? (
                          <Link
                            component="button"
                            type="button"
                            color="primary"
                            underline="hover"
                            sx={{
                              fontWeight: 600,
                              textAlign: "left",
                            }}
                            onClick={() =>
                              navigate(
                                `/devices/${item.instrumentId}?edit=1&returnToOrder=${orderId}`,
                              )
                            }
                          >
                            {item.instrumentName ?? "—"}
                          </Link>
                        ) : (
                          item.instrumentName ?? "—"
                        )}
                        {displayedVerifications.length > 0 && (
                          <Stack spacing={0.75} sx={{ mt: 0.75 }}>
                            {displayedVerifications.map((verification) => {
                              const number = verificationNumbers.get(verification.id);
                              const resultLabel = getVerificationResultLabel(verification);

                              return (
                                <Stack
                                  key={verification.id}
                                  direction="row"
                                  spacing={0.75}
                                  sx={{ alignItems: "center", flexWrap: "wrap" }}
                                >
                                  <Button
                                    size="small"
                                    variant="text"
                                    sx={{ minWidth: 0, px: 0.5 }}
                                    onClick={() =>
                                      navigate(`/verifications/${verification.id}`)
                                    }
                                  >
                                    Поверка №{number}
                                  </Button>
                                  <Chip
                                    size="small"
                                    color={getVerificationColor(verification)}
                                    label={
                                      verification.archived
                                        ? "Архивная"
                                        : resultLabel
                                          ? resultLabel
                                          : VERIFICATION_STATUS_LABELS[verification.status]
                                    }
                                  />
                                  <Typography variant="caption" color="text.secondary">
                                    {VERIFICATION_TYPE_LABELS[verification.verificationType]} · {formatVerificationDate(verification.verificationDate)}
                                    {verification.validUntil &&
                                      verification.result === "SUITABLE" &&
                                      ` · действует до ${formatVerificationDate(verification.validUntil)}`}
                                  </Typography>
                                </Stack>
                              );
                            })}
                          </Stack>
                        )}
                      </TableCell>
                      <TableCell>{item.modification ?? "—"}</TableCell>
                      <TableCell>{item.serialNumber ?? "—"}</TableCell>
                      <TableCell>{item.instrumentTypeName ?? "—"}</TableCell>
                      <TableCell sx={{ minWidth: 150 }}>
                        <Stack direction="row" spacing={0.5} sx={{ flexWrap: "wrap" }}>
                          {item.requestedOperations.map((operation) => (
                            <Chip
                              key={operation}
                              label={OPERATION_LABELS[operation]}
                              size="small"
                            />
                          ))}
                        </Stack>
                        {item.comment && (
                          <Typography color="text.secondary" variant="caption" sx={{ display: "block", mt: 0.5 }}>
                            {item.comment}
                          </Typography>
                        )}
                      </TableCell>
                      <TableCell align="right">
                        <Stack
                          direction="row"
                          spacing={0.5}
                          sx={{
                            flexWrap: "wrap",
                            justifyContent: "flex-end",
                            alignItems: "center",
                          }}
                        >
                          {item.requestedOperations.includes("verification") &&
                            item.instrumentId &&
                            (hasActiveVerification ? (
                              <Chip
                                size="small"
                                label="Есть активная поверка"
                              />
                            ) : (
                              <Button
                                size="small"
                                variant="outlined"
                                onClick={() => {
                                  closeExpandedRow();
                                  setCreatingVerificationItemId(item.id);
                                  setVerificationDate(getTodayDate());
                                  setVerificationType("PRIMARY");
                                  setMethodology("");
                                }}
                              >
                                Создать поверку
                              </Button>
                            ))}
                          {(editable || allowInstrumentAssignment) && !item.instrumentId && (
                            <Button
                              size="small"
                              variant="outlined"
                              onClick={() => {
                                closeExpandedRow();
                                startAssigningInstrument(item);
                              }}
                            >
                              Назначить СИ
                            </Button>
                          )}
                          {instrumentTypes.some(
                            (instrumentType) =>
                              instrumentType.id === item.instrumentTypeId &&
                              instrumentType.isComposite,
                          ) && item.instrumentId && (
                            <Button
                              size="small"
                              variant="outlined"
                              onClick={() => {
                                closeExpandedRow();
                                setComponentItemId(item.id);
                                setSelectedComponentIds(item.componentInstrumentIds);
                                updateComponentsMutation.reset();
                              }}
                            >
                              Состав СИ{item.componentInstrumentIds.length > 0 ? ` (${item.componentInstrumentIds.length})` : ""}
                            </Button>
                          )}
                          {editable && (
                            <>
                              <Button
                                size="small"
                                onClick={() => {
                                  closeExpandedRow();
                                  startEditing(item);
                                }}
                              >
                                Изменить
                              </Button>
                              <Button
                                size="small"
                                color="error"
                                disabled={deleteMutation.isPending}
                                onClick={() => removeItem(item.id)}
                              >
                                Удалить
                              </Button>
                            </>
                          )}
                        </Stack>
                      </TableCell>
                    </TableRow>

                    {expanded && (
                      <TableRow key={`${item.id}-details`}>
                        <TableCell colSpan={7} sx={{ py: 2, backgroundColor: "action.hover" }}>
                          <Stack spacing={1.5} sx={{ maxWidth: 720 }}>
                            {componentItemId === item.id && (
                              <>
                                <Typography variant="subtitle2">Состав СИ</Typography>
                                <Typography variant="body2" color="text.secondary">
                                  Выберите приборы, входящие в комплект этого СИ. Доступны только приборы того же узла.
                                </Typography>
                                {componentCandidatesQuery.isLoading && (
                                  <Typography variant="body2" color="text.secondary">
                                    Загрузка списка СИ...
                                  </Typography>
                                )}
                                {componentCandidatesQuery.isError && (
                                  <Alert severity="error">
                                    Не удалось загрузить список СИ: {componentCandidatesQuery.error.message}
                                  </Alert>
                                )}
                                {componentCandidatesQuery.data?.length === 0 && (
                                  <Alert severity="info">
                                    Кандидаты не найдены. Проверьте, что у основного СИ указан узел и на этом узле зарегистрированы другие СИ.
                                  </Alert>
                                )}
                                {componentCandidatesQuery.data?.map((candidate) => {
                                  const candidateType = instrumentTypes.find(
                                    (instrumentType) => instrumentType.id === candidate.instrumentTypeId,
                                  );
                                  return (
                                    <FormControlLabel
                                      key={candidate.id}
                                      control={
                                        <Checkbox
                                          checked={selectedComponentIds.includes(candidate.id)}
                                          disabled={!editable || updateComponentsMutation.isPending}
                                          onChange={(event) =>
                                            setSelectedComponentIds((current) =>
                                              event.target.checked
                                                ? [...current, candidate.id]
                                                : current.filter((id) => id !== candidate.id),
                                            )
                                          }
                                        />
                                      }
                                      label={
                                        <Stack spacing={0}>
                                          <Typography variant="body2">
                                            {candidate.name ?? candidateType?.name ?? "СИ"}
                                          </Typography>
                                          <Typography variant="caption" color="text.secondary">
                                            {candidateType?.name ?? "Тип не указан"} · Зав. № {candidate.serialNumber}
                                          </Typography>
                                        </Stack>
                                      }
                                    />
                                  );
                                })}
                                {componentCandidatesQuery.data &&
                                  selectedComponentIds
                                    .filter(
                                      (id) =>
                                        !componentCandidatesQuery.data.some(
                                          (candidate) => candidate.id === id,
                                        ),
                                    )
                                    .map((id) => (
                                      <FormControlLabel
                                        key={id}
                                        control={
                                          <Checkbox
                                            checked
                                            disabled={!editable || updateComponentsMutation.isPending}
                                            onChange={() =>
                                              setSelectedComponentIds((current) =>
                                                current.filter((value) => value !== id),
                                              )
                                            }
                                          />
                                        }
                                        label={
                                          <Typography variant="body2" color="warning.main">
                                            Сохранённый компонент {id} недоступен на текущем узле — исключить из состава
                                          </Typography>
                                        }
                                      />
                                    ))}
                                {componentCandidatesQuery.data &&
                                  selectedComponentIds.some(
                                    (id) =>
                                      !componentCandidatesQuery.data.some(
                                        (candidate) => candidate.id === id,
                                      ),
                                  ) && (
                                    <Alert severity="warning">
                                      Недоступные компоненты необходимо исключить из состава перед сохранением.
                                    </Alert>
                                  )}
                                {updateComponentsMutation.isError && (
                                  <Alert severity="error">
                                    Не удалось сохранить состав СИ: {updateComponentsMutation.error.message}
                                  </Alert>
                                )}
                                <Stack direction="row" spacing={1}>
                                  {editable && (
                                    <Button
                                      size="small"
                                      variant="contained"
                                      disabled={
                                        updateComponentsMutation.isPending ||
                                        componentCandidatesQuery.isLoading ||
                                        componentCandidatesQuery.isError ||
                                        !componentCandidatesQuery.data ||
                                        selectedComponentIds.some(
                                          (id) => !componentCandidatesQuery.data?.some((candidate) => candidate.id === id),
                                        )
                                      }
                                      onClick={() =>
                                        updateComponentsMutation.mutate(
                                          { itemId: item.id, instrumentIds: selectedComponentIds },
                                          { onSuccess: () => setComponentItemId(null) },
                                        )
                                      }
                                    >
                                      {updateComponentsMutation.isPending ? "Сохранение..." : "Сохранить состав"}
                                    </Button>
                                  )}
                                  <Button
                                    size="small"
                                    disabled={updateComponentsMutation.isPending}
                                    onClick={closeExpandedRow}
                                  >
                                    {editable ? "Отмена" : "Закрыть"}
                                  </Button>
                                </Stack>
                              </>
                            )}

                            {creatingVerificationItemId === item.id && (
                              <>
                                <Typography variant="subtitle2">Создание поверки</Typography>
                                <TextField
                                  label="Дата поверки"
                                  type="date"
                                  size="small"
                                  value={verificationDate}
                                  onChange={(event) => setVerificationDate(event.target.value)}
                                  slotProps={{ inputLabel: { shrink: true } }}
                                />
                                <TextField
                                  select
                                  label="Тип поверки"
                                  size="small"
                                  value={verificationType}
                                  onChange={(event) =>
                                    setVerificationType(event.target.value as VerificationType)
                                  }
                                >
                                  {Object.entries(VERIFICATION_TYPE_LABELS).map(([value, label]) => (
                                    <MenuItem key={value} value={value}>
                                      {label}
                                    </MenuItem>
                                  ))}
                                </TextField>
                                <TextField
                                  label="Методика (необязательно)"
                                  size="small"
                                  value={methodology}
                                  onChange={(event) => setMethodology(event.target.value)}
                                />
                                {createVerificationMutation.error && (
                                  <Alert severity="error">
                                    {createVerificationMutation.error.message}
                                  </Alert>
                                )}
                                <Stack direction="row" spacing={1}>
                                  <Button
                                    size="small"
                                    variant="contained"
                                    disabled={createVerificationMutation.isPending || !verificationDate}
                                    onClick={() =>
                                      createVerificationMutation.mutate(
                                        {
                                          orderItemId: item.id,
                                          verificationDate,
                                          verificationType,
                                          methodology,
                                        },
                                        {
                                          onSuccess: (verification) =>
                                            navigate(
                                              `/verifications/${verification.id}?returnTo=${encodeURIComponent(`/orders/${orderId}`)}`,
                                            ),
                                        },
                                      )
                                    }
                                  >
                                    {createVerificationMutation.isPending ? "Создание..." : "Сохранить поверку"}
                                  </Button>
                                  <Button
                                    size="small"
                                    disabled={createVerificationMutation.isPending}
                                    onClick={() => setCreatingVerificationItemId(null)}
                                  >
                                    Отмена
                                  </Button>
                                </Stack>
                              </>
                            )}

                            {assigningItemId === item.id && (
                              <>
                                <Typography variant="subtitle2">Назначение средства измерений</Typography>
                                <Stack spacing={1}>
                                  <TextField
                                    label="Код метки — отсканируйте QR или штрихкод"
                                    size="small"
                                    value={labelValue}
                                    autoFocus
                                    disabled={
                                      lookupLabelMutation.isPending ||
                                      bindLabelMutation.isPending ||
                                      assignInstrumentMutation.isPending ||
                                      createDeviceMutation.isPending ||
                                      scannedLabel?.status === "BOUND"
                                    }
                                    onChange={(event) => {
                                      setLabelValue(event.target.value);
                                      setScannedLabel(null);
                                      setLabelScanError(null);
                                      setContinueWithoutLabel(false);
                                    }}
                                    onKeyDown={(event) => {
                                      if (event.key === "Enter") {
                                        event.preventDefault();
                                        lookupScannedLabel();
                                      }
                                    }}
                                  />
                                  <Stack direction="row" spacing={1}>
                                    <Button
                                      size="small"
                                      variant="outlined"
                                      disabled={
                                        lookupLabelMutation.isPending ||
                                        bindLabelMutation.isPending ||
                                        assignInstrumentMutation.isPending ||
                                        createDeviceMutation.isPending ||
                                        !labelValue.trim()
                                      }
                                      onClick={lookupScannedLabel}
                                    >
                                      {lookupLabelMutation.isPending ? "Проверка..." : "Проверить метку"}
                                    </Button>
                                    {!scannedLabel && !continueWithoutLabel && (
                                      <Button
                                        size="small"
                                        disabled={
                                          lookupLabelMutation.isPending ||
                                          bindLabelMutation.isPending ||
                                          assignInstrumentMutation.isPending
                                        }
                                        onClick={() => {
                                          setContinueWithoutLabel(true);
                                          setLabelScanError(null);
                                          lookupLabelMutation.reset();
                                        }}
                                      >
                                        Продолжить без метки
                                      </Button>
                                    )}
                                  </Stack>
                                  {scannedLabel && (
                                    <Alert
                                      severity={
                                        scannedLabel.status === "AVAILABLE"
                                          ? "success"
                                          : "info"
                                      }
                                    >
                                      {scannedLabel.status === "AVAILABLE"
                                        ? `Метка ${scannedLabel.value} выпущена и свободна. После выбора или создания карточки она будет привязана к этому СИ.`
                                        : `Метка ${scannedLabel.value} уже связана с карточкой СИ ${scannedLabel.instrumentId}. Эта карточка будет назначена позиции заказа.`}
                                    </Alert>
                                  )}
                                  {lookupLabelMutation.isError && (
                                    <Alert severity="error">
                                      Не удалось найти метку. Проверьте код и повторите сканирование.
                                    </Alert>
                                  )}
                                  {labelScanError && (
                                    <Alert severity="error">{labelScanError}</Alert>
                                  )}
                                  {bindLabelMutation.isError && (
                                    <Alert severity="error">
                                      Не удалось привязать метку: {bindLabelMutation.error.message}
                                    </Alert>
                                  )}
                                  {assignInstrumentMutation.isError && (
                                    <Alert severity="error">
                                      Не удалось назначить СИ: {assignInstrumentMutation.error.message}
                                    </Alert>
                                  )}
                                </Stack>
                                {(scannedLabel || continueWithoutLabel) && (
                                  creatingDeviceItemId === item.id ? (
                                    <Stack spacing={1.5}>
                                      <Typography variant="body2" color="text.secondary">
                                        Новая карточка будет создана для этого заказчика без узла. Узел можно указать отдельно после создания.
                                      </Typography>
                                      <CreateDeviceForm
                                        instrumentTypeId={item.instrumentTypeId ?? undefined}
                                        initialSerialNumber={newDeviceSerialNumber}
                                        isPending={createDeviceMutation.isPending}
                                        onSubmit={createDeviceForItem}
                                      />
                                      {createDeviceMutation.isError && (
                                        <Alert severity="error">{createDeviceMutation.error.message}</Alert>
                                      )}
                                      <Button
                                        size="small"
                                        disabled={createDeviceMutation.isPending}
                                        onClick={() => setCreatingDeviceItemId(null)}
                                      >
                                        Назад к поиску СИ
                                      </Button>
                                    </Stack>
                                  ) : (
                                    <>
                                      {scannedLabel?.status === "BOUND" ? (
                                        <Alert severity="info">
                                          Используется уже связанная с меткой карточка СИ. Изменить прибор для этой метки нельзя.
                                        </Alert>
                                      ) : (
                                        <DeviceSelector
                                          value={selectedInstrumentId}
                                        customerId={customerId}
                                        excludedInstrumentIds={items.flatMap((otherItem) =>
                                          otherItem.id !== item.id && otherItem.instrumentId
                                            ? [otherItem.instrumentId]
                                            : [],
                                        )}
                                        instrumentTypeId={item.instrumentTypeId}
                                        onChange={(deviceId) => {
                                          setSelectedInstrumentId(deviceId);
                                          setLabelScanError(null);
                                        }}
                                        onCreateDevice={(serialNumber) => {
                                          setNewDeviceSerialNumber(serialNumber);
                                          setCreatingDeviceItemId(item.id);
                                        }}
                                          requireUnmatchedSerial
                                        />
                                      )}
                                      <Stack direction="row" spacing={1}>
                                        <Button
                                          size="small"
                                          variant="contained"
                                          disabled={
                                            bindLabelMutation.isPending ||
                                            assignInstrumentMutation.isPending ||
                                            !selectedInstrumentId
                                          }
                                          onClick={() => saveInstrumentAssignment(item.id)}
                                        >
                                          Назначить СИ
                                        </Button>
                                        <Button
                                          size="small"
                                          disabled={
                                            bindLabelMutation.isPending ||
                                            assignInstrumentMutation.isPending
                                          }
                                          onClick={cancelAssigningInstrument}
                                        >
                                          Отмена
                                        </Button>
                                      </Stack>
                                    </>
                                  )
                                )}
                              </>
                            )}

                            {editingItemId === item.id && (
                              <>
                                <Typography variant="subtitle2">Операции по позиции</Typography>
                                <Stack direction="row" sx={{ flexWrap: "wrap" }}>
                                  {OPERATION_OPTIONS.filter(
                                    ([operation]) =>
                                      operation !== "battery_replacement" ||
                                      editedOperations.includes("battery_replacement") ||
                                      instrumentTypes.some(
                                        (instrumentType) =>
                                          instrumentType.id === item.instrumentTypeId &&
                                          instrumentType.batteryReplacementAllowed,
                                      ),
                                  ).map(([operation, label]) => (
                                    <FormControlLabel
                                      key={operation}
                                      control={
                                        <Checkbox
                                          checked={editedOperations.includes(operation)}
                                          onChange={() => toggleOperation(operation)}
                                        />
                                      }
                                      label={label}
                                    />
                                  ))}
                                </Stack>
                                <Stack direction="row" spacing={1}>
                                  <Button
                                    size="small"
                                    variant="contained"
                                    disabled={updateMutation.isPending || editedOperations.length === 0}
                                    onClick={() => saveEdit(item.id)}
                                  >
                                    Сохранить
                                  </Button>
                                  <Button
                                    size="small"
                                    disabled={updateMutation.isPending}
                                    onClick={() => setEditingItemId(null)}
                                  >
                                    Отмена
                                  </Button>
                                </Stack>
                              </>
                            )}
                          </Stack>
                        </TableCell>
                      </TableRow>
                    )}
                  </Fragment>
                );
              })}
            </TableBody>
          </Table>
        </TableContainer>
      )}
    </Stack>
  );
}
