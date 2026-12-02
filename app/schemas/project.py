from marshmallow import EXCLUDE, Schema, fields, validate


class ProjectCreateSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    project_title = fields.String(
        required=True,
        validate=validate.Length(min=1, max=255),
    )

    nickname = fields.String(
        required=False,
        allow_none=True,
        validate=validate.Length(max=255),
    )

    project_code = fields.String(
        required=False,
        allow_none=True,
        validate=validate.Length(max=100),
    )

    status = fields.String(
        required=False,
        allow_none=True,
        validate=validate.Length(max=100),
    )

    customer_id = fields.Integer(
        required=True,
        strict=True,
    )

    supplier_id = fields.Integer(
        required=True,
        strict=True,
    )


class ProjectUpdateSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    project_title = fields.String(
        validate=validate.Length(min=1, max=255),
    )

    nickname = fields.String(
        required=False,
        allow_none=True,
        validate=validate.Length(max=255),
    )

    project_code = fields.String(
        required=False,
        allow_none=True,
        validate=validate.Length(max=100),
    )

    status = fields.String(
        required=False,
        allow_none=True,
        validate=validate.Length(max=100),
    )

    customer_id = fields.Integer(
        strict=True,
    )

    supplier_id = fields.Integer(
        strict=True,
    )


class ProjectResponseSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    id = fields.Integer(required=True)
    project_code = fields.String(allow_none=True)
    project_title = fields.String(required=True)
    nickname = fields.String(allow_none=True)
    status = fields.String(allow_none=True)
    customer_id = fields.Integer(allow_none=True)
    supplier_id = fields.Integer(allow_none=True)
    current_step_date = fields.String(required=False, allow_none=True)
    current_step_date_label = fields.String(required=False, allow_none=True)
    step_date = fields.String(required=False, allow_none=True)
    step_date_label = fields.String(required=False, allow_none=True)
    margin_percentage = fields.Raw(allow_none=True)
    margin_percent = fields.Raw(allow_none=True)
    created_at = fields.DateTime(required=True)
    updated_at = fields.DateTime(required=True)


class ProjectSummaryItemSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    id = fields.Integer(required=True)
    project_code = fields.String(allow_none=True)
    project_title = fields.String(required=True)
    nickname = fields.String(allow_none=True)
    customer_id = fields.Integer(allow_none=True)
    customer_name = fields.String(allow_none=True)
    supplier_id = fields.Integer(allow_none=True)
    supplier_name = fields.String(allow_none=True)
    current_step_number = fields.Integer(required=True)
    total_steps = fields.Integer(required=True)
    completed_steps_count = fields.Integer(required=False, allow_none=True)
    current_step_label = fields.String(required=True)
    current_form_code = fields.String(required=False, allow_none=True)
    current_step_date = fields.String(required=False, allow_none=True)
    current_step_date_label = fields.String(required=False, allow_none=True)
    step_date = fields.String(required=False, allow_none=True)
    step_date_label = fields.String(required=False, allow_none=True)
    progress_percentage = fields.Integer(required=True)
    status = fields.String(required=True)
    next_action = fields.String(allow_none=True)
    target_delivery_date = fields.String(allow_none=True)
    total_value = fields.Raw(allow_none=True)
    margin_percentage = fields.Raw(allow_none=True)
    margin_percent = fields.Raw(allow_none=True)
    currency = fields.String(required=True)
    customer_payment_status = fields.String(required=True)
    supplier_payment_status = fields.String(required=True)
    created_at = fields.DateTime(required=True)
    updated_at = fields.DateTime(required=True)


class ProjectListResponseSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    success = fields.Boolean(required=True)
    message = fields.String(required=True)
    data = fields.List(fields.Nested(ProjectSummaryItemSchema), required=True)


class ProjectSearchQuerySchema(Schema):
    class Meta:
        unknown = EXCLUDE

    q = fields.String(required=False, allow_none=True)


class MatchedItemSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    id = fields.Integer(required=True)
    description = fields.String(allow_none=True)
    quantity = fields.Raw(allow_none=True)
    unit_price = fields.Raw(allow_none=True)
    total_amount = fields.Raw(allow_none=True)
    hsn_sac = fields.String(allow_none=True)
    step_number = fields.Integer(allow_none=True)
    step_name = fields.String(allow_none=True)


class ProjectSearchItemSchema(ProjectSummaryItemSchema):
    matched_items = fields.List(fields.Nested(MatchedItemSchema), required=False)


class ProjectSearchResponseSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    success = fields.Boolean(required=True)
    message = fields.String(required=True)
    data = fields.List(fields.Nested(ProjectSearchItemSchema), required=True)
