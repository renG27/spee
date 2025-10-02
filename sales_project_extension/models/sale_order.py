# reng27/so_pj_extension/so_pj_extension-702928c9257ef167e0e1c1f6021595ddf7abd262/sales_project_extension/models/sale_order.py

import logging
from odoo import models, fields

_logger = logging.getLogger(__name__)

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    project_id = fields.Many2one(
        'project.project',
        string='Project Template',
        help="The project to which tasks from this order will be assigned."
    )

    def action_confirm(self):
        _logger.info("--- Starting action_confirm override for SO: %s ---", self.name)
        res = super(SaleOrder, self).action_confirm()
        _logger.info("--- Standard action_confirm completed for SO: %s ---", self.name)

        for order in self:
            order.refresh()
            _logger.info("Processing confirmed order: %s", order.name)
            
            tasks = order.tasks_ids
            if not tasks:
                _logger.warning("No tasks were found linked to SO %s after confirmation.", order.name)
                continue
            
            _logger.info("Found %s tasks linked to SO %s: %s", len(tasks), order.name, tasks.mapped('name'))

            task_materials_map = {}
            current_task_id = False
            for line in order.order_line:
                _logger.info("Analyzing SO Line: Product [%s]", line.product_id.name)
                if line.is_service and line.task_id:
                    _logger.info("Line is a service and created Task ID: %s (%s)", line.task_id.id, line.task_id.name)
                    current_task_id = line.task_id.id
                    if current_task_id not in task_materials_map:
                        task_materials_map[current_task_id] = []
                
                elif current_task_id and line.product_id.type in ['product', 'consu']:
                    material_vals = (0, 0, {
                        'product_id': line.product_id.id,
                        'quantity': line.product_uom_qty,
                    })
                    _logger.info("Line is a material, adding to queue for Task ID %s: %s", current_task_id, material_vals)
                    task_materials_map[current_task_id].append(material_vals)

            _logger.info("Final materials map for SO %s: %s", order.name, task_materials_map)

            for task_id, materials in task_materials_map.items():
                if materials:
                    _logger.info("Writing %s material lines to Task ID %s", len(materials), task_id)
                    self.env['project.task'].browse(task_id).write({
                        'material_line_ids': materials
                    })
        
        _logger.info("--- Finished action_confirm override for SO: %s ---", self.name)
        return res


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    parent_task_id = fields.Many2one(
        'project.task',
        string='Parent Task',
        help="Optional: Select a parent task for the task created by this line."
    )

    def _timesheet_create_task_prepare_values(self, project):
        _logger.info("--- Preparing to create task for SO Line: %s ---", self.name)
        
        values = super()._timesheet_create_task_prepare_values(project)
        _logger.info("Original values from super: %s", values)

        if self.order_id.project_id:
            values['project_id'] = self.order_id.project_id.id
            _logger.info("Overrode project_id with value from SO Header: %s", self.order_id.project_id.id)

        if self.parent_task_id:
            values['parent_id'] = self.parent_task_id.id
            _logger.info("Set parent_id from SO Line's parent_task_id: %s", self.parent_task_id.id)
        else:
            _logger.info("No parent_task_id was set on the SO Line.")
            
        _logger.info("Final values for new task: %s", values)
        return values
