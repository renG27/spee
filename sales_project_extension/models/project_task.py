from odoo import models, fields

class ProjectTask(models.Model):
    _inherit = 'project.task'

    # Field to link to the new material lines model
    material_line_ids = fields.One2many(
        'project.task.material',
        'task_id',
        string='Required Materials'
    )

class ProjectTaskMaterial(models.Model):
    _name = 'project.task.material'
    _description = 'Required Material for a Task'

    task_id = fields.Many2one('project.task', string='Task', required=True, ondelete='cascade')
    product_id = fields.Many2one('product.product', string='Product', required=True)
    quantity = fields.Float(string='Quantity', default=1.0)
    uom_id = fields.Many2one('uom.uom', string='Unit of Measure', related='product_id.uom_id', readonly=True)